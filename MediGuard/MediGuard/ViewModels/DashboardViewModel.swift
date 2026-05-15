import Foundation
import SwiftData
import UserNotifications

@MainActor
final class DashboardViewModel: ObservableObject {
    @Published var adherencePercent = 0
    @Published var currentStreak = 0
    @Published var missedThisWeek = 0
    @Published var isLidOpen = false
    @Published var flashedCompartmentId: Int?
    @Published var weeklyAdherence: [Double] = []
    @Published var todayDoses: [DoseSlot] = []
    @Published var recentAlerts: [RecentAlert] = []
    @Published var compartments: [CompartmentSchedule] = []

    func load(modelContext: ModelContext) {
        let meds = (try? modelContext.fetch(
            FetchDescriptor<Medication>(sortBy: [SortDescriptor(\.compartmentId)])
        )) ?? []

        let since = Calendar.current.date(byAdding: .day, value: -7, to: Date()) ?? Date()
        let events = (try? modelContext.fetch(FetchDescriptor<MedicationEvent>(
            predicate: #Predicate { $0.timestamp >= since },
            sortBy: [SortDescriptor(\.timestamp, order: .reverse)]
        ))) ?? []

        compartments = meds.map { buildCompartment($0, events: events) }

        let today = Date().weekdayAbbreviation
        todayDoses = meds
            .filter { $0.dayOfWeek == today }
            .map { buildDoseSlot($0, events: events) }
            .sorted { $0.time < $1.time }

        let missedEvents = events.filter {
            $0.eventType == MedicationEventType.missed.rawValue ||
            $0.eventType == MedicationEventType.notTaken.rawValue
        }
        recentAlerts = Array(missedEvents.prefix(3).map { event in
            let status = MedicationEventType(rawValue: event.eventType)?.status ?? .missed
            let medName = meds.first { $0.compartmentId == event.compartmentId }?.name ?? "Medication"
            return RecentAlert(
                title: status == .missed ? "\(medName) dose missed" : "\(medName) not confirmed",
                detail: "\(event.day) · \(Int(event.confidenceScore * 100))% confidence",
                status: status
            )
        })

        updateRollups()
    }

    func applyEvent(_ event: MedicationEvent, modelContext: ModelContext) {
        modelContext.insert(event)
        try? modelContext.save()
        load(modelContext: modelContext)
        if let type = MedicationEventType(rawValue: event.eventType) {
            sendNotificationIfNeeded(event: event, type: type)
        }
        flash(compartmentId: event.compartmentId)
    }

    private func buildCompartment(_ med: Medication, events: [MedicationEvent]) -> CompartmentSchedule {
        let medEvents = events.filter { $0.compartmentId == med.compartmentId }
        let status = medEvents.first.flatMap { MedicationEventType(rawValue: $0.eventType)?.status } ?? deriveStatus(for: med)
        let history = medEvents.compactMap { MedicationEventType(rawValue: $0.eventType)?.status }
        return CompartmentSchedule(
            id: med.compartmentId,
            day: med.dayOfWeek,
            medicationName: med.name,
            doseAmount: med.dosage,
            doseTime: med.scheduledTime,
            status: status,
            history: history
        )
    }

    private func buildDoseSlot(_ med: Medication, events: [MedicationEvent]) -> DoseSlot {
        let latest = events.first { $0.compartmentId == med.compartmentId }
        let status = latest.flatMap { MedicationEventType(rawValue: $0.eventType)?.status } ?? deriveStatus(for: med)
        return DoseSlot(
            time: med.scheduledTime,
            medicationName: med.name,
            amount: med.dosage,
            status: status,
            confidence: latest?.confidenceScore ?? 0
        )
    }

    private func deriveStatus(for med: Medication) -> MedicationStatus {
        let f = DateFormatter()
        f.dateFormat = "HH:mm"
        guard let scheduled = f.date(from: med.scheduledTime) else { return .upcoming }
        let cal = Calendar.current
        let sMin = cal.component(.hour, from: scheduled) * 60 + cal.component(.minute, from: scheduled)
        let nMin = cal.component(.hour, from: Date()) * 60 + cal.component(.minute, from: Date())
        if nMin > sMin + 30 { return .missed }
        if abs(nMin - sMin) <= 30 { return .dueSoon }
        return .upcoming
    }

    private func flash(compartmentId: Int) {
        flashedCompartmentId = compartmentId
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.9) { [weak self] in
            self?.flashedCompartmentId = nil
        }
    }

    private func updateRollups() {
        let statuses = compartments.map(\.status)
        let taken = statuses.filter { $0 == .taken }.count
        missedThisWeek = statuses.filter { $0 == .missed || $0 == .notTaken }.count
        adherencePercent = statuses.isEmpty ? 0 : Int(Double(taken) / Double(statuses.count) * 100)
        let resolved = compartments.filter { $0.status == .taken || $0.status == .missed || $0.status == .notTaken }
        currentStreak = resolved.reversed().prefix(while: { $0.status == .taken }).count
        weeklyAdherence = compartments.map {
            switch $0.status {
            case .taken: return 1.0
            case .dueSoon: return 0.68
            case .upcoming: return 0.34
            case .missed, .notTaken: return 0.12
            }
        }
    }

    private func sendNotificationIfNeeded(event: MedicationEvent, type: MedicationEventType) {
        guard type == .missed || type == .notTaken else { return }
        let recentHistory: [MedicationStatus]
        if compartments.indices.contains(event.compartmentId) {
            recentHistory = Array(compartments[event.compartmentId].history.prefix(3))
        } else {
            recentHistory = []
        }
        let urgent = recentHistory.count >= 3 && recentHistory.allSatisfy { $0 == .missed || $0 == .notTaken }
        let content = UNMutableNotificationContent()
        content.title = "MediGuard Alert"
        content.body = urgent
            ? "Urgent: 3 consecutive doses missed"
            : "Medication not taken (\(event.day))"
        content.sound = .default
        UNUserNotificationCenter.current().add(
            UNNotificationRequest(identifier: UUID().uuidString, content: content, trigger: nil)
        )
    }
}
