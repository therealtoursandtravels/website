import SwiftUI
import UserNotifications

struct Trip: Codable, Identifiable { var id = UUID(); var name: String; var date: Date; var days: Int }

/// Trip reminders are kept on this iPhone only and never sent to a server.
@MainActor final class TripStore: ObservableObject {
    @Published var trips: [Trip] { didSet { UserDefaults.standard.set(try? JSONEncoder().encode(trips), forKey: "trips") } }
    init() { trips = UserDefaults.standard.data(forKey: "trips").flatMap { try? JSONDecoder().decode([Trip].self, from: $0) } ?? [] }

    static func fireDate(_ t: Trip) -> Date? {
        let cal = Calendar.current
        guard let d = cal.date(byAdding: .day, value: -t.days, to: t.date) else { return nil }
        return cal.date(bySettingHour: 10, minute: 0, second: 0, of: d)
    }
    /// Returns a message when the reminder could not be set.
    func add(_ t: Trip) async -> String? {
        guard let fire = Self.fireDate(t), fire > Date() else { return "That reminder time has already passed. Choose fewer days before travel." }
        let center = UNUserNotificationCenter.current()
        guard (try? await center.requestAuthorization(options: [.alert, .sound])) == true else {
            return "Notifications are off. Turn them on in Settings > Real Tours."
        }
        let c = UNMutableNotificationContent()
        c.title = t.name
        c.body = "Your trip starts on \(t.date.formatted(date: .long, time: .omitted)). Check your tickets, passport and visa."
        c.sound = .default
        let parts = Calendar.current.dateComponents([.year, .month, .day, .hour, .minute], from: fire)
        do {
            try await center.add(UNNotificationRequest(identifier: t.id.uuidString, content: c, trigger: UNCalendarNotificationTrigger(dateMatching: parts, repeats: false)))
        } catch { return "The reminder could not be saved. Please try again." }
        trips.append(t); trips.sort { $0.date < $1.date }
        return nil
    }
    func remove(_ s: IndexSet) {
        UNUserNotificationCenter.current().removePendingNotificationRequests(withIdentifiers: s.map { trips[$0].id.uuidString })
        trips.remove(atOffsets: s)
    }
}

struct RemindersView: View {
    @StateObject private var store = TripStore()
    @Environment(\.dismiss) private var dismiss
    @State private var name = ""
    @State private var date = Calendar.current.date(byAdding: .day, value: 14, to: Date())!
    @State private var days = 3
    @State private var problem: String?

    var body: some View {
        NavigationStack {
            Form {
                Section("New reminder") {
                    TextField("Trip name, for example Kashmir", text: $name)
                    DatePicker("Travel date", selection: $date, in: Date()..., displayedComponents: .date)
                    Picker("Remind me", selection: $days) {
                        ForEach([1, 2, 3, 7, 15, 30], id: \.self) { Text($0 == 1 ? "1 day before" : "\($0) days before").tag($0) }
                    }.pickerStyle(.menu).tint(Color.brand)
                    Button("Set reminder") {
                        let t = Trip(name: name.trimmingCharacters(in: .whitespaces), date: date, days: days)
                        Task { problem = await store.add(t); if problem == nil { name = "" } }
                    }.disabled(name.trimmingCharacters(in: .whitespaces).isEmpty)
                }
                Section {
                    if store.trips.isEmpty { Text("No reminders yet").foregroundStyle(.secondary) }
                    ForEach(store.trips) { t in
                        VStack(alignment: .leading, spacing: 3) {
                            Text(t.name).font(.headline)
                            Text("Travel \(t.date.formatted(date: .abbreviated, time: .omitted)), reminder \(t.days) day\(t.days == 1 ? "" : "s") before at 10 am")
                                .font(.subheadline).foregroundStyle(.secondary)
                        }
                    }.onDelete(perform: store.remove)
                } header: { Text("My trips") } footer: { Text("Reminders stay on this device. Swipe left on a trip to remove it.") }
            }
            .navigationTitle("Trip reminders").navigationBarTitleDisplayMode(.inline)
            .toolbar { ToolbarItem(placement: .confirmationAction) { Button { dismiss() } label: { Text("Done").foregroundStyle(Color.brand) } } }
            .alert("Reminder not set", isPresented: Binding(get: { problem != nil }, set: { if !$0 { problem = nil } })) { Button("OK") {} } message: { Text(problem ?? "") }
        }.tint(Color.brand)
        #if DEBUG
        .onAppear { if let t = UserDefaults.standard.string(forKey: "trip") { name = t } }
        #endif
    }
}
