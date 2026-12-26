// safari <address or file.html> <w> <h> <out-prefix> <first wait s> <name~wait s~js> …   the page in the Mac's own Safari engine, off screen; one picture per step. Build: swiftc -O safari.swift -o /tmp/safari
import Cocoa
import WebKit
let a = CommandLine.arguments, W = Double(a[2])!, H = Double(a[3])!, out = a[4], first = Double(a[5])!, steps = Array(a[6...])
let app = NSApplication.shared; app.setActivationPolicy(.prohibited)
let cfg = WKWebViewConfiguration(); cfg.websiteDataStore = .nonPersistent()
let hook = "window.__err=[];addEventListener('error',e=>__err.push(String(e.message)+' '+(e.error&&e.error.stack||'').slice(0,200)));addEventListener('unhandledrejection',e=>__err.push(String(e.reason)));for(const k of ['error','warn']){const o=console[k];console[k]=(...x)=>{__err.push(k+': '+x.map(String).join(' ').slice(0,400));o(...x);};}window.__n=0;(function c(){__n++;requestAnimationFrame(c)})();"
cfg.userContentController.addUserScript(WKUserScript(source: hook, injectionTime: .atDocumentStart, forMainFrameOnly: true))
let web = WKWebView(frame: NSRect(x: 0, y: 0, width: W, height: H), configuration: cfg)
let occ = Selector(("_setWindowOcclusionDetectionEnabled:"))
if web.responds(to: occ) { typealias F = @convention(c) (AnyObject, Selector, Bool) -> Void; unsafeBitCast(web.method(for: occ), to: F.self)(web, occ, false) }
let win = NSWindow(contentRect: NSRect(x: -6000, y: 0, width: W, height: H), styleMask: [.borderless], backing: .buffered, defer: false); win.contentView = web; win.orderFrontRegardless()
@MainActor func js(_ s: String) async -> Any? { do { return try await web.callAsyncJavaScript(s, arguments: [:], in: nil, contentWorld: .page) } catch { return "JS failed: \((error as NSError).userInfo["WKJavaScriptExceptionMessage"] ?? error.localizedDescription)" } }
func nap(_ s: Double) async { try? await Task.sleep(nanoseconds: UInt64(s * 1e9)) }
@MainActor func shot(_ name: String) async { let c = WKSnapshotConfiguration(); c.afterScreenUpdates = true
  do { let im = try await web.takeSnapshot(configuration: c); if let t = im.tiffRepresentation, let r = NSBitmapImageRep(data: t), let d = r.representation(using: .png, properties: [:]) { try d.write(to: URL(fileURLWithPath: "\(out)-\(name).png")) } } catch { print("snapshot failed", error) } }
Task { @MainActor in
  if a[1].hasPrefix("http") {
    // keep test visits out of the site's visitor numbers
    let rules = "[" + ["squarespace\\\\.com/api/census", "squarespace\\\\.com/api/1/performance", "/api/census", "sqs-analytics", "google-analytics", "googletagmanager", "facebook\\\\.net", "adsrvr"].map { "{\"trigger\":{\"url-filter\":\"\($0)\"},\"action\":{\"type\":\"block\"}}" }.joined(separator: ",") + "]"
    do { if let l = try await WKContentRuleListStore.default().compileContentRuleList(forIdentifier: "quiet", encodedContentRuleList: rules) { web.configuration.userContentController.add(l) } } catch { print("no quiet list:", error); exit(3) }
    web.load(URLRequest(url: URL(string: a[1])!))
  } else { let u = URL(fileURLWithPath: a[1]); web.loadFileURL(u, allowingReadAccessTo: u.deletingLastPathComponent()) }
  await nap(first)
  let ua = await js("return navigator.userAgent.split(' ').slice(-2).join(' ')+' | frames '+__n+' | flat '+document.documentElement.classList.contains('flat')+' | wide '+document.documentElement.scrollWidth+' tall '+document.documentElement.scrollHeight+' | halyard '+document.fonts.check('300 40px halyard-display')") ?? "-"; print(out.split(separator: "/").last!, ua)
  for s in steps { let p = s.split(separator: "~", maxSplits: 2, omittingEmptySubsequences: false).map(String.init); if !p[2].isEmpty { let r = await js(p[2]); if let r = r as? String, !r.isEmpty { print(p[0], r) } }; await nap(Double(p[1])!); await shot(p[0]) }
  print(out.split(separator: "/").last!, "errors:", await js("return __err.length?JSON.stringify([...new Set(__err)].slice(0,6)):'none'") ?? "-"); exit(0)
}
DispatchQueue.main.asyncAfter(deadline: .now() + 55) { print("gave up after 55 s"); exit(2) }
app.run()
