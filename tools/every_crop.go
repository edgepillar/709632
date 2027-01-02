// Could image2ascii have printed the four odd characters of rows 4 to 7 from the icon of Zenon's own site? No.
//
// This goes through every whole-pixel crop of the icon that keeps the emblem's full width and starts at or above its top, and through
// every number of rows from 8 up: 352,775,010 settings. Each goes through image2ascii's own way of shrinking a picture (nfnt/resize, Lanczos3, whole
// numbers only, written out again below). The ramp's limits may lie anywhere, as long as their order stays. Where the other 148 characters come out
// right, can any of the four be what it is on the chain?
//
// The same is asked of a program that dithers by a fixed pattern, so that neighbouring cells have limits of their own: two sets of limits,
// as on a checkerboard, or four in a 2 x 2 pattern. With those all 152 characters can come out, but then row 3 can't keep the seven z of its
// middle, (3, 21) to (3, 27). An outside reader asked all of this first and found the same numbers (issue 2 of this repository).
//
// And could the four have had a letter of their own? The filter overshoots just inside an edge, and the program then prints L beside the f of
// a full cell. Somebody who renamed the letters by hand may have made q of a rare L. For that the three q's, at least, have to be brighter than
// every other z of rows 4 to 7.
//
// It takes a few minutes and nothing but Go:
//
//	curl -L -o icon.png https://arquivo.pt/wayback/20211012141244id_/https://zenon.network/favicon/apple-touch-icon.png
//	go run tools/every_crop.go icon.png data/data.json
package main

import (
	"encoding/json"
	"fmt"
	"image/png"
	"log"
	"math"
	"os"
	"runtime"
	"sync"
)

const size = 180 // the icon is 180 x 180 pixels

type pixels [size][38][3]uint8 // a crop after the first pass: 38 columns, all rows of the icon

type taps struct { // which pixels make a new one, and how much each counts
	first  int
	weight []int32
	sum    int32
}

func lanczos3(x float64) float64 {
	sinc := func(x float64) float64 {
		if x = math.Abs(x) * math.Pi; x < 1.220703e-4 {
			return 1
		}
		return math.Sin(x) / x
	}
	if x <= -3 || x >= 3 {
		return 0
	}
	return sinc(x) * sinc(x*0.3333333333333333)
}

// createWeights8 of nfnt/resize, for one new pixel
func weights(n int, scale float64) taps {
	length := 6 * int(math.Max(math.Ceil(scale), 1))
	x := scale*(float64(n)+0.5) - 0.5
	t := taps{first: int(x) - length/2 + 1, weight: make([]int32, length)}
	for i := range t.weight {
		t.weight[i] = int32(int16(lanczos3((x-float64(t.first)-float64(i))*math.Min(1/scale, 1)) * 256))
		t.sum += t.weight[i]
	}
	return t
}

func within(v, max int) int { return min(max, v*b2i(v > 0)) }
func b2i(b bool) int {
	if b {
		return 1
	}
	return 0
}

// resizeRGBA of nfnt/resize, for one new pixel: a whole-number division, then cut to 0 to 255
func (t taps) mix(length int, pixel func(int) [3]uint8) (out [3]uint8) {
	var sum [3]int32
	for i, w := range t.weight {
		if w != 0 {
			p := pixel(within(t.first+i, length-1))
			for k := range sum {
				sum[k] += w * int32(p[k])
			}
		}
	}
	for k := range sum {
		out[k] = uint8(min(255, max(0, sum[k]/t.sum)))
	}
	return
}

type cell struct{ row, column, rank int }

// The brightness of each character so far, darkest and brightest. q stands for two steps, one on either side of the 1, so it is kept apart
type seen struct {
	low, high [9]int
	q         []int
}

func start() (s seen) {
	for i := range s.low {
		s.low[i], s.high[i] = math.MaxInt, -1
	}
	return
}

func (s seen) copy() seen {
	s.q = append([]int{}, s.q...)
	return s
}

// add says whether ordered limits can still give every character seen so far
func (s *seen) add(rank, v int) bool {
	if rank == 5 {
		s.q = append(s.q, v)
	} else {
		s.low[rank], s.high[rank] = min(s.low[rank], v), max(s.high[rank], v)
		for k := range s.low {
			if k < rank && s.high[k] >= s.low[rank] || k > rank && s.low[k] <= s.high[rank] {
				return false
			}
		}
	}
	darker := max(s.high[0], s.high[1], s.high[2], s.high[3], s.high[4])
	for _, q := range s.q {
		if q <= darker || q >= s.low[8] || q >= s.low[6] && q <= s.high[6] {
			return false
		}
	}
	return true
}

func main() {
	log.SetFlags(0)
	if len(os.Args) != 3 {
		log.Fatal("usage: go run tools/every_crop.go icon.png data/data.json")
	}
	file, err := os.Open(os.Args[1])
	if err != nil {
		log.Fatal(err)
	}
	picture, err := png.Decode(file)
	if err != nil || picture.Bounds().Dx() != size || picture.Bounds().Dy() != size {
		log.Fatal("this isn't the icon: it should be a PNG of 180 x 180 pixels")
	}
	var icon [size][size][3]uint8
	for y := range icon {
		for x := range icon[y] {
			r, g, b, _ := picture.At(x, y).RGBA()
			icon[y][x] = [3]uint8{uint8(r >> 8), uint8(g >> 8), uint8(b >> 8)}
		}
	}
	var data struct{ Rows []string }
	text, err := os.ReadFile(os.Args[2])
	if err == nil {
		err = json.Unmarshal(text, &data)
	}
	if err != nil {
		log.Fatal(err)
	}
	ranks := map[byte]int{' ': 0, '.': 1, ',': 2, ':': 3, ';': 4, 'q': 5, '1': 6, 'z': 8}
	odd := []cell{{4, 24, 5}, {5, 21, 5}, {6, 18, 5}, {7, 15, 6}}
	// these sort out nearly all settings, so they come first
	cells := []cell{{7, 7, 0}, {7, 19, 0}, {7, 16, 0}, {4, 17, 0}, {6, 20, 0}, {4, 16, 0}, {4, 21, 0}, {7, 8, 0}, {7, 17, 0}}
	for row := 4; row < 8; row++ {
	next:
		for column := range 38 {
			for _, c := range append(odd, cells...) {
				if c.row == row && c.column == column {
					continue next
				}
			}
			cells = append(cells, cell{row, column, 0})
		}
	}
	for i, c := range cells {
		cells[i].rank = ranks[data.Rows[c.row][c.column]]
	}

	var crops []*pixels // left edge 0 to 42, right edge 139 to 180: the emblem lies between 42 and 139
	for left := 0; left <= 42; left++ {
		for right := 139; right <= size; right++ {
			p := new(pixels)
			for column := range 38 {
				t := weights(column, float64(right-left)/38)
				for y := range p {
					p[y][column] = t.mix(right-left, func(i int) [3]uint8 { return icon[y][left+i] })
				}
			}
			crops = append(crops, p)
		}
	}
	bright := func(p *pixels, top, height int, t taps, column int) int {
		v := t.mix(height, func(i int) [3]uint8 { return p[top+i][column] })
		return int(v[0]) + int(v[1]) + int(v[2])
	}

	ends := []cell{{3, 21, 8}, {3, 27, 8}} // of the seven z in row 3
	patterns := []struct {
		name string
		sets int
		of   func(cell) int
	}{
		{"four sets of limits in a 2 x 2 pattern", 4, func(c cell) int { return c.row&1*2 + c.column&1 }},
		{"two sets of limits, as on a checkerboard", 2, func(c cell) int { return (c.row + c.column) & 1 }},
		{"one set of limits, as in image2ascii", 1, func(c cell) int { return 0 }},
	}
	// how often the other 148 characters can come out, all 152, and all 152 with both ends in row 3
	type count [3][3]int
	tried, found, hits, brightest := 0, count{}, [4]int{}, 0
	var lock sync.Mutex
	var all sync.WaitGroup
	heights := make(chan int)
	for range max(1, runtime.NumCPU()/2) {
		all.Add(1)
		go func() {
			defer all.Done()
			for height := range heights {
				n, good, hit, most := 0, count{}, [4]int{}, 0
				for rows := 8; rows <= height; rows++ {
					var down [8]taps
					for r := 3; r < 8; r++ {
						down[r] = weights(r, float64(height)/float64(rows))
					}
					for top := 0; top <= 13 && top+height <= size; top++ {
					setting:
						for _, p := range crops {
							n++
							for k, pattern := range patterns { // what fails with four sets fails with two, and what fails with two fails with one
								var s [4]seen
								for i := range pattern.sets {
									s[i] = start()
								}
								fits := func(cells []cell) bool {
									for _, c := range cells {
										if !s[pattern.of(c)].add(c.rank, bright(p, top, height, down[c.row], c.column)) {
											return false
										}
									}
									return true
								}
								if !fits(cells) {
									continue setting
								}
								good[k][0]++
								if pattern.sets == 1 {
									for i, c := range odd {
										with := s[0].copy()
										if with.add(c.rank, bright(p, top, height, down[c.row], c.column)) {
											hit[i]++
										}
									}
									dimmest, others := math.MaxInt, 0
									for _, c := range odd[:3] {
										dimmest = min(dimmest, bright(p, top, height, down[c.row], c.column))
									}
									for _, c := range cells {
										if c.rank == 8 {
											others = max(others, bright(p, top, height, down[c.row], c.column))
										}
									}
									most += b2i(dimmest > others)
								}
								if fits(odd) {
									good[k][1]++
									if fits(ends) {
										good[k][2]++
									}
								}
							}
						}
					}
				}
				lock.Lock()
				tried += n
				for k := range found {
					for i := range found[k] {
						found[k][i] += good[k][i]
					}
				}
				for i := range hits {
					hits[i] += hit[i]
				}
				brightest += most
				lock.Unlock()
			}
		}()
	}
	for height := size; height >= 8; height-- {
		heights <- height
	}
	close(heights)
	all.Wait()
	fmt.Printf("%d settings\n", tried)
	for k := len(patterns) - 1; k >= 0; k-- {
		fmt.Printf("\n%s: the other 148 characters can come out in %d of them, all 152 in %d, and with both ends of the z in row 3 in %d\n",
			patterns[k].name, found[k][0], found[k][1], found[k][2])
		if patterns[k].sets == 1 {
			for i, c := range odd {
				fmt.Printf("  (%d, %d) can be the chain's %c in %d of these\n", c.row, c.column, data.Rows[c.row][c.column], hits[i])
			}
			fmt.Printf("  the three q's are brighter than every other z in %d of these\n", brightest)
		}
	}
	if tried != 352775010 || hits != [4]int{} || brightest != 0 || found != (count{{105266, 3406, 0}, {70039, 832, 0}, {15182, 0, 0}}) {
		log.Fatal("\nFAILED: other numbers were expected")
	}
	fmt.Println("\nALL PASS: not one of the four can come from this icon and this program, wherever the limits lie, nor can a fixed pattern give them together with row 3")
}
