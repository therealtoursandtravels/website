import SwiftUI

@main
struct RealToursApp: App {
    @UIApplicationDelegateAdaptor(AppDelegate.self) var delegate
    var body: some Scene { WindowGroup { RootView().environmentObject(Router.shared) } }
}

/// Where the app should go: website pages, the reminders sheet, or the offline screen.
@MainActor final class Router: ObservableObject {
    static let shared = Router()
    static let host = "www.therealtoursandtravels.com"
    @Published var showReminders = false
    @Published var offline = false
    @Published var loaded = false
    @Published var target: URL?

    func open(_ item: String) {
        guard item == "reminders" else { target = Router.page(item); return }
        // Opened from the Home Screen icon: wait until the app is fully on screen, or iOS leaves coloured text half drawn.
        Task { @MainActor in
            while UIApplication.shared.applicationState != .active { try? await Task.sleep(nanoseconds: 100_000_000) }
            try? await Task.sleep(nanoseconds: 400_000_000)
            showReminders = true
        }
    }
    static func page(_ path: String) -> URL { URL(string: "https://\(host)\(path)?source=app")! }
}

final class AppDelegate: NSObject, UIApplicationDelegate {
    func application(_ application: UIApplication, configurationForConnecting session: UISceneSession,
                     options: UIScene.ConnectionOptions) -> UISceneConfiguration {
        if let item = options.shortcutItem { Task { @MainActor in Router.shared.open(item.type) } }
        let config = UISceneConfiguration(name: nil, sessionRole: session.role)
        config.delegateClass = SceneDelegate.self
        return config
    }
}

final class SceneDelegate: NSObject, UIWindowSceneDelegate {
    func windowScene(_ scene: UIWindowScene, performActionFor item: UIApplicationShortcutItem) async -> Bool {
        await MainActor.run { Router.shared.open(item.type) }
        return true
    }
}

extension Color { static let brand = Color(red: 0.62, green: 0.137, blue: 0.169) }

struct RootView: View {
    @EnvironmentObject var router: Router
    var body: some View {
        ZStack {
            Color.white.ignoresSafeArea()
            WebView().ignoresSafeArea(.container, edges: .bottom)
            if router.offline { OfflineView() }
            else if !router.loaded {
                ZStack { Color.white.ignoresSafeArea(); Image("Logo").resizable().scaledToFit().frame(width: 190) }
                    .accessibilityLabel("The Real Tours and Travels")
            }
        }
        .sheet(isPresented: $router.showReminders) { RemindersView() }
        .onAppear {
            #if DEBUG
            if let p = UserDefaults.standard.string(forKey: "open") { router.open(p) }
            #endif
        }
    }
}

struct OfflineView: View {
    @EnvironmentObject var router: Router
    var body: some View {
        VStack(spacing: 18) {
            Image("Logo").resizable().scaledToFit().frame(width: 130)
            Text("You are offline").font(.title2.bold())
            Text("Check your internet connection and try again. You can still call us.")
                .multilineTextAlignment(.center).foregroundStyle(.secondary)
            Button("Try again") { router.offline = false; router.loaded = false; router.target = Router.page("/") }
                .buttonStyle(.borderedProminent)
            Link("Call +91 98431 21212", destination: URL(string: "tel:+919843121212")!)
            Button("Trip reminders") { router.showReminders = true }
        }
        .padding(32).frame(maxWidth: .infinity, maxHeight: .infinity).background(Color.white).tint(Color("Brand"))
    }
}
