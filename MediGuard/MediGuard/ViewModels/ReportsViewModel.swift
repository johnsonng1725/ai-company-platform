import Foundation
import SwiftData
import SwiftUI

struct CalendarAdherenceDay: Identifiable {
    let id = UUID()
    var dayNumber: Int
    var status: MedicationStatus
}

struct WeekSummary: Identifiable {
    let id = UUID()
    var title: String
    var percent: Int
}

@MainActor
final class ReportsViewModel: ObservableObject {
    @Published var calendarDays: [CalendarAdherenceDay] = []
    @Published var weekSummaries: [WeekSummary] = []
    @Published var lastThirtyDayEvents: [MedicationEvent] = []

    func load(modelContext: ModelContext) {
        let start = Calendar.current.date(byAdding: .day, value: -30, to: Date()) ?? Date()
        let descriptor = FetchDescriptor<MedicationEvent>(
            predicate: #Predicate { $0.timestamp >= start },
            sortBy: [SortDescriptor(\.timestamp, order: .reverse)]
        )
        lastThirtyDayEvents = (try? modelContext.fetch(descriptor)) ?? []
        buildCalendar()
        buildWeekSummaries()
    }

    func generateReport() -> URL {
        let url = FileManager.default.temporaryDirectory.appending(path: "MediGuard-Doctor-Report.txt")
        var lines = ["MediGuard Adherence Report", "Generated: \(Date().formatted())", ""]
        lines += weekSummaries.map { "\($0.title): \($0.percent)% adherence" }
        try? lines.joined(separator: "\n").write(to: url, atomically: true, encoding: .utf8)
        return url
    }

    private func buildCalendar() {
        let calendar = Calendar.current
        let now = Date()
        let thisMonth = calendar.component(.month, from: now)
        let thisYear = calendar.component(.year, from: now)
        let range = calendar.range(of: .day, in: .month, for: now) ?? 1..<31
        calendarDays = range.map { day in
            let events = lastThirtyDayEvents.filter {
                calendar.component(.day, from: $0.timestamp) == day &&
                calendar.component(.month, from: $0.timestamp) == thisMonth &&
                calendar.component(.year, from: $0.timestamp) == thisYear
            }
            let status: MedicationStatus
            if events.contains(where: { $0.eventType == MedicationEventType.missed.rawValue || $0.eventType == MedicationEventType.notTaken.rawValue }) {
                status = .missed
            } else if events.contains(where: { $0.eventType == MedicationEventType.taken.rawValue }) {
                status = .taken
            } else {
                status = day % 5 == 0 ? .dueSoon : .upcoming
            }
            return CalendarAdherenceDay(dayNumber: day, status: status)
        }
    }

    private func buildWeekSummaries() {
        let calendar = Calendar.current
        let now = Date()
        weekSummaries = (1...4).map { weekNumber in
            let weeksAgo = 4 - weekNumber
            let start = calendar.date(byAdding: .day, value: -(weeksAgo + 1) * 7, to: now) ?? now
            let end = calendar.date(byAdding: .day, value: -weeksAgo * 7, to: now) ?? now
            let weekEvents = lastThirtyDayEvents.filter { $0.timestamp >= start && $0.timestamp < end }
            guard !weekEvents.isEmpty else { return WeekSummary(title: "Week \(weekNumber)", percent: 0) }
            let taken = weekEvents.filter { $0.eventType == MedicationEventType.taken.rawValue }.count
            return WeekSummary(title: "Week \(weekNumber)", percent: Int(Double(taken) / Double(weekEvents.count) * 100))
        }
    }
}
