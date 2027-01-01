// Runs the page in the WebKit that ships with macOS, the engine behind Safari, at the size of a phone.
// Playwright's WebKit is a separate build, so this is the closest check to an iPhone without one.
//
//   swiftc -O tests/safari.swift -o /tmp/safari && /tmp/safari https://709632.com/ 393 659
//
// It needs the Xcode command line tools and an https or localhost address, and it opens no visible window.
// The button that asks a Zenon node is left alone, so nothing but the page itself is loaded.
import AppKit
import WebKit

setvbuf(stdout, nil, _IONBF, 0)
let arg = CommandLine.arguments
guard arg.count > 1, let url = URL(string: arg[1]) else { print("usage: safari URL [WIDTH HEIGHT]"); exit(2) }
let width = arg.count > 3 ? Double(arg[2])! : 393, height = arg.count > 3 ? Double(arg[3])! : 659

// Everything the page complains about: script errors and requests its security policy stops. "ResizeObserver loop" is no
// error: the browser says it will report the other new sizes in the next frame. It turns up now and then on a busy Mac.
let listen = """
const say = t => webkit.messageHandlers.say.postMessage(t);
addEventListener("error", e => e.message.startsWith("ResizeObserver loop") || say("error: " + e.message));
addEventListener("unhandledrejection", e => say("rejection: " + e.reason));
addEventListener("securitypolicyviolation", e => say("policy: " + e.effectiveDirective + " " + e.blockedURI));
"""

// Each check returns the text to print; it passes when that text starts with the expected one.
let wait = "const until = async f => { const end = Date.now() + 8000; while (!f() && Date.now() < end) await new Promise(r => setTimeout(r, 100)) }; const $ = s => document.querySelector(s);"
let checks: [(name: String, script: String, expected: String)] = [
  ("chain data verifies", "await until(() => $('#vLog').children.length > 9); const t = [...document.querySelectorAll('#vLog li')].map(e => e.textContent); return t.filter(x => x.startsWith('✓')).length + ' green, ' + t.filter(x => x.startsWith('✗')).length + ' red'", "9 green, 0 red"),
  ("fonts load", "await document.fonts.ready; return [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family).sort().join(' and ')", "Archivo and Inconsolata"),
  ("nothing sticks out", "return document.documentElement.scrollWidth <= document.documentElement.clientWidth ? 'fits' : 'too wide'", "fits"),
  ("the drawings fit their boxes", "const s = [...document.querySelectorAll('.stele')].filter(e => e.offsetParent); return s.filter(e => e.scrollWidth <= e.clientWidth && e.querySelector('.r').getBoundingClientRect().width > 200).length + ' of ' + s.length", "4 of 4"),
  ("buttons are 44 px high", "const s = [...document.querySelectorAll('a, button, select, input:not([type=radio])')].filter(e => e.offsetParent && getComputedStyle(e).display !== 'inline' && e.getBoundingClientRect().height < 43.5); return s.length + ' too small'", "0 too small"),
  ("part one opens", "$('#quest1 input').value = '2100'; $('#quest1 button.solid').click(); return ($('#questOut1').innerText.match(/oblige|dilemma|hurry|disorder/g) || []).join(' ')", "oblige dilemma hurry disorder"),
  ("Taproot opens the envelope", "const k = $('#key'); k.value = 'Taproot'; k.dispatchEvent(new Event('input', {bubbles: true})); await until(() => $('#res .pt')); return $('#res .pt')?.textContent || 'closed'", "wall nation drive smoke"),
  ("the words lead to the address", "$('#deriveBtn').click(); await until(() => $('#match').textContent.includes('Match')); return $('#addr').textContent", "z1qrn3jeapt848zxg3akf2ewhrxxwsa945sj798s"),
  ("the converter redraws the emblem", "$('.lens button[data-l=conv]').click(); return $('#cvN').innerText.replace(/\\s+/g, ' ')", "303 of 304"),
  ("another site can't be reached", "return await fetch('https://example.org/').then(() => 'reached', () => 'stopped')", "stopped"),
]

final class Listener: NSObject, WKNavigationDelegate, WKScriptMessageHandler {
  var said: [String] = []
  func userContentController(_ c: WKUserContentController, didReceive m: WKScriptMessage) { said.append("\(m.body)") }
  func webView(_ v: WKWebView, didFail n: WKNavigation!, withError e: Error) { print("FAIL  the page doesn't load: \(e.localizedDescription)"); exit(1) }
  func webView(_ v: WKWebView, didFailProvisionalNavigation n: WKNavigation!, withError e: Error) { print("FAIL  the page doesn't load: \(e.localizedDescription)"); exit(1) }
}

let app = NSApplication.shared
app.setActivationPolicy(.prohibited)
let listener = Listener(), setup = WKWebViewConfiguration()
setup.websiteDataStore = .nonPersistent()
if #available(macOS 14.0, *) { setup.preferences.inactiveSchedulingPolicy = .none }  // the page is in no window, so don't slow its timers
setup.userContentController.add(listener, name: "say")
setup.userContentController.addUserScript(WKUserScript(source: listen, injectionTime: .atDocumentStart, forMainFrameOnly: true))
let view = WKWebView(frame: NSRect(x: 0, y: 0, width: width, height: height), configuration: setup)
view.navigationDelegate = listener
view.customUserAgent = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"
view.load(URLRequest(url: url))

DispatchQueue.main.asyncAfter(deadline: .now() + 120) { print("FAIL  no result after two minutes"); exit(1) }
Task { @MainActor in
  while view.isLoading { try? await Task.sleep(nanoseconds: 100_000_000) }
  var failed = 0
  for c in checks {
    var got = "no answer"
    do { got = "\(try await view.callAsyncJavaScript(wait + c.script, arguments: [:], in: nil, contentWorld: .page) ?? "nothing")" } catch { got = "script error: \(error)" }
    let ok = got.hasPrefix(c.expected); failed += ok ? 0 : 1
    print("\(ok ? "ok   " : "FAIL ") \(c.name): \(got)")
  }
  let expected = ["policy: connect-src https://example.org/"]  // the last check asks for this one
  let ok = listener.said == expected; failed += ok ? 0 : 1
  print("\(ok ? "ok   " : "FAIL ") no script errors: \(ok ? "none" : listener.said.joined(separator: "; "))")
  print(failed == 0 ? "\(Int(width)) x \(Int(height)): ALL PASS" : "\(failed) FAILED")
  exit(failed == 0 ? 0 : 1)
}
app.run()
