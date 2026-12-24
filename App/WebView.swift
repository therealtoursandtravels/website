import SwiftUI
import WebKit
import SafariServices

struct WebView: UIViewRepresentable {
    @EnvironmentObject var router: Router
    func makeCoordinator() -> Coordinator { Coordinator() }

    func makeUIView(context: Context) -> WKWebView {
        let config = WKWebViewConfiguration()
        config.allowsInlineMediaPlayback = true
        let c = config.userContentController
        c.addUserScript(WKUserScript(source: Self.early, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        c.addUserScript(WKUserScript(source: Self.late, injectionTime: .atDocumentEnd, forMainFrameOnly: true))
        c.add(Handler(context.coordinator), name: "app")
        let web = WKWebView(frame: .zero, configuration: config)
        web.navigationDelegate = context.coordinator
        web.uiDelegate = context.coordinator
        web.allowsBackForwardNavigationGestures = true
        web.isOpaque = false; web.backgroundColor = .white
        let refresh = UIRefreshControl()
        refresh.addTarget(context.coordinator, action: #selector(Coordinator.reload(_:)), for: .valueChanged)
        web.scrollView.refreshControl = refresh
        context.coordinator.web = web
        web.load(URLRequest(url: Router.page("/")))
        return web
    }

    func updateUIView(_ web: WKWebView, context: Context) {
        guard let url = router.target else { return }
        DispatchQueue.main.async { router.target = nil }
        web.load(URLRequest(url: url))
    }

    /// Tells the website it is running as an installed app, before its own scripts run.
    static let early = """
    try{Object.defineProperty(navigator,'standalone',{get:()=>true})}catch(e){}
    window.print=()=>webkit.messageHandlers.app.postMessage({a:'print'});
    if(!navigator.share)navigator.share=d=>{webkit.messageHandlers.app.postMessage({a:'share',t:[d.title,d.text,d.url].filter(Boolean).join('\\n')});return Promise.resolve()};
    """
    /// Hides Google sign-in (Google blocks it in app web views) and adds the Trip reminders card on the app home.
    static let late = """
    webkit.messageHandlers.app.postMessage({a:'ready'});
    (()=>{const s=document.createElement('style');
    s.textContent='[data-google],.gnote,.gbtn+.aor,.gbtn~.aor,.app-install,.ios-tip,.ios-arrow{display:none!important}.ios-rem{display:flex;align-items:center;gap:14px;width:100%;text-align:left;margin:14px 0;padding:14px 16px;border:1px solid #eadfdf;border-radius:16px;background:#fff;color:#2a2a2a;font:500 16px Jost,sans-serif}.ios-rem small{display:block;font-size:13.5px;font-weight:400;color:#6b6b6b}.ios-rem i{font-style:normal;margin-left:auto;color:#9E232B;font-size:22px}';
    document.head.append(s);
    const h=document.querySelector('.app-home');
    if(h){const b=document.createElement('button');b.type='button';b.className='ios-rem';
    b.innerHTML='<span>Trip reminders<small>Get a reminder on your iPhone before you travel</small></span><i>\\u203A</i>';
    b.onclick=()=>webkit.messageHandlers.app.postMessage({a:'reminders'});h.append(b);}
    })();
    """

    /// Avoids a retain cycle between the web view and its message handler.
    final class Handler: NSObject, WKScriptMessageHandler {
        weak var target: Coordinator?
        init(_ t: Coordinator) { target = t }
        func userContentController(_ c: WKUserContentController, didReceive m: WKScriptMessage) {
            guard m.frameInfo.securityOrigin.host == Router.host, let d = m.body as? [String: String] else { return }
            target?.message(d)
        }
    }

    @MainActor final class Coordinator: NSObject, WKNavigationDelegate, WKUIDelegate {
        weak var web: WKWebView?
        private var popup: WKWebView?
        private var popupController: UIViewController?

        private var top: UIViewController? {
            var v = UIApplication.shared.connectedScenes.compactMap { ($0 as? UIWindowScene)?.keyWindow }.first?.rootViewController
            while let p = v?.presentedViewController { v = p }
            return v
        }
        private func own(_ u: URL) -> Bool { u.host == Router.host || u.host == "therealtoursandtravels.com" }

        @objc func reload(_ r: UIRefreshControl) {
            if web?.url == nil { web?.load(URLRequest(url: Router.page("/"))) } else { web?.reload() }
        }

        func message(_ d: [String: String]) {
            switch d["a"] {
            case "ready": Router.shared.loaded = true; Router.shared.offline = false   // page is readable: hide the logo screen, pictures keep loading
            case "reminders": Router.shared.showReminders = true
            case "print":
                guard let web else { return }
                let p = UIPrintInteractionController.shared
                let info = UIPrintInfo.printInfo(); info.jobName = web.title ?? "The Real Tours and Travels"
                p.printInfo = info; p.printFormatter = web.viewPrintFormatter()
                if UIDevice.current.userInterfaceIdiom == .pad { p.present(from: CGRect(x: web.bounds.midX, y: 80, width: 1, height: 1), in: web, animated: true) }
                else { p.present(animated: true) }
            case "share":
                guard let web else { return }
                let s = UIActivityViewController(activityItems: [d["t"] ?? ""], applicationActivities: nil)
                s.popoverPresentationController?.sourceView = web
                s.popoverPresentationController?.sourceRect = CGRect(x: web.bounds.midX, y: web.bounds.midY, width: 1, height: 1)
                top?.present(s, animated: true)
            default: break
            }
        }

        // MARK: Links
        func webView(_ w: WKWebView, decidePolicyFor action: WKNavigationAction,
                     decisionHandler done: @escaping (WKNavigationActionPolicy) -> Void) {
            guard let url = action.request.url, let scheme = url.scheme?.lowercased() else { return done(.allow) }
            if action.targetFrame?.isMainFrame == false && ["http", "https", "about", "data", "blob"].contains(scheme) { return done(.allow) }
            if ["about", "blob", "data"].contains(scheme) { return done(.allow) }
            if !["http", "https"].contains(scheme) {          // tel, mailto, whatsapp, upi and other apps
                if scheme != "javascript" && scheme != "file" { UIApplication.shared.open(url) }
                return done(.cancel)
            }
            if w === popup {
                if own(url) && !url.path.hasSuffix(".pdf") { closePopup(); web?.load(action.request); return done(.cancel) }
                if external(url) { closePopup(); UIApplication.shared.open(url); return done(.cancel) }
                showPopup(); return done(.allow)
            }
            if own(url) {
                if url.path.lowercased().hasSuffix(".pdf") { safari(url); return done(.cancel) }
                return done(.allow)
            }
            if external(url) { UIApplication.shared.open(url); return done(.cancel) }
            if action.navigationType == .linkActivated { safari(url); return done(.cancel) }
            done(.allow)                                       // payment and bank redirects stay in the app
        }

        private func external(_ u: URL) -> Bool {
            let h = u.host ?? ""
            return ["wa.me", "whatsapp.com", "maps.google.com", "maps.app.goo.gl", "instagram.com", "facebook.com", "youtube.com", "linkedin.com"]
                .contains { h == $0 || h.hasSuffix("." + $0) }
        }
        private func safari(_ u: URL) { top?.present(SFSafariViewController(url: u), animated: true) }

        // MARK: New windows (target=_blank, window.open, bank pages)
        func webView(_ w: WKWebView, createWebViewWith config: WKWebViewConfiguration, for action: WKNavigationAction,
                     windowFeatures: WKWindowFeatures) -> WKWebView? {
            closePopup()
            let p = WKWebView(frame: .zero, configuration: config)
            p.navigationDelegate = self; p.uiDelegate = self
            popup = p
            return p
        }
        private func showPopup() {
            guard let p = popup, popupController == nil else { return }
            let c = UIViewController(); c.view.backgroundColor = .white
            p.frame = c.view.bounds; p.autoresizingMask = [.flexibleWidth, .flexibleHeight]; c.view.addSubview(p)
            c.navigationItem.leftBarButtonItem = UIBarButtonItem(systemItem: .close, primaryAction: UIAction { [weak self] _ in self?.closePopup() })
            let n = UINavigationController(rootViewController: c); popupController = n
            top?.present(n, animated: true)
        }
        private func closePopup() { popupController?.dismiss(animated: true); popupController = nil; popup = nil }
        func webViewDidClose(_ w: WKWebView) { if w === popup { closePopup() } }

        // MARK: Loading state
        func webView(_ w: WKWebView, didFinish n: WKNavigation!) {
            guard w === web else { return }
            w.scrollView.refreshControl?.endRefreshing(); Router.shared.loaded = true; Router.shared.offline = false
        }
        func webView(_ w: WKWebView, didFailProvisionalNavigation n: WKNavigation!, withError e: Error) { failed(w, e) }
        func webView(_ w: WKWebView, didFail n: WKNavigation!, withError e: Error) { failed(w, e) }
        private func failed(_ w: WKWebView, _ e: Error) {
            guard w === web else { return }
            w.scrollView.refreshControl?.endRefreshing()
            let c = (e as NSError).code
            if [NSURLErrorNotConnectedToInternet, NSURLErrorTimedOut, NSURLErrorCannotFindHost, NSURLErrorCannotConnectToHost,
                NSURLErrorNetworkConnectionLost, NSURLErrorDNSLookupFailed, NSURLErrorDataNotAllowed].contains(c) { Router.shared.offline = true }
        }
        func webViewWebContentProcessDidTerminate(_ w: WKWebView) { w.reload() }

        // MARK: Website dialogs
        func webView(_ w: WKWebView, runJavaScriptAlertPanelWithMessage m: String, initiatedByFrame f: WKFrameInfo, completionHandler done: @escaping () -> Void) {
            ask(m, cancel: false) { _ in done() }
        }
        func webView(_ w: WKWebView, runJavaScriptConfirmPanelWithMessage m: String, initiatedByFrame f: WKFrameInfo, completionHandler done: @escaping (Bool) -> Void) {
            ask(m, cancel: true, done)
        }
        private func ask(_ m: String, cancel: Bool, _ done: @escaping (Bool) -> Void) {
            guard let top else { return done(false) }
            let a = UIAlertController(title: nil, message: m, preferredStyle: .alert)
            if cancel { a.addAction(UIAlertAction(title: "Cancel", style: .cancel) { _ in done(false) }) }
            a.addAction(UIAlertAction(title: "OK", style: .default) { _ in done(true) })
            top.present(a, animated: true)
        }
        /// Microphone is only offered to our own website; iOS still asks the customer.
        func webView(_ w: WKWebView, requestMediaCapturePermissionFor o: WKSecurityOrigin, initiatedByFrame f: WKFrameInfo,
                     type: WKMediaCaptureType, decisionHandler done: @escaping (WKPermissionDecision) -> Void) {
            done(o.host == Router.host ? .grant : .deny)
        }
    }
}
