import Foundation
import SwiftData
import SwiftUI

enum BLEState: String {
    case scanning
    case connecting
    case connected
    case disconnected
}

enum MedicationStatus: String, Codable, CaseIterable, Identifiable {
    case taken
    case dueSoon
    case upcoming
    case missed
    case notTaken

    var id: String { rawValue }

    var label: String {
        switch self {
        case .taken: return "Taken"
        case .dueSoon: return "Pending"
        case .upcoming: return "Upcoming"
        case .missed: return "Missed"
        case .notTaken: return "Not Taken"
        }
    }

    var symbol: String {
        switch self {
        case .taken: return "checkmark"
        case .dueSoon: return "hourglass"
        case .upcoming: return "clock"
        case .missed: return "xmark"
        case .notTaken: return "exclamationmark"
        }
    }

    var color: Color {
        switch self {
        case .taken: return .teal
        case .dueSoon: return .amber
        case .upcoming: return .textSecondary
        case .missed, .notTaken: return .red
        }
    }

    var dimColor: Color {
        switch self {
        case .taken: return .tealDim
        case .dueSoon: return .amberDim
        case .upcoming: return .surface
        case .missed, .notTaken: return .redDim
        }
    }
}

enum MedicationEventType: String, Codable, CaseIterable {
    case taken = "TAKEN"
    case notTaken = "NOT_TAKEN"
    case missed = "MISSED"

    var status: MedicationStatus {
        switch self {
        case .taken: return .taken
        case .notTaken: return .notTaken
        case .missed: return .missed
        }
    }
}

@Model
final class MedicationEvent {
    var compartmentId: Int
    var day: String
    var eventType: String
    var confidenceScore: Double
    var timestamp: Date

    init(
        compartmentId: Int,
        day: String,
        eventType: MedicationEventType,
        confidenceScore: Double,
        timestamp: Date
    ) {
        self.compartmentId = compartmentId
        self.day = day
        self.eventType = eventType.rawValue
        self.confidenceScore = confidenceScore
        self.timestamp = timestamp
    }
}

struct BLEMedicationPayload: Codable, Equatable {
    let compartmentId: Int
    let day: String
    let eventType: MedicationEventType
    let confidenceScore: Double
    let timestampMs: Int

    enum CodingKeys: String, CodingKey {
        case compartmentId = "compartment_id"
        case day
        case eventType = "event_type"
        case confidenceScore = "confidence_score"
        case timestampMs = "timestamp_ms"
    }
}

struct DoseSlot: Identifiable, Equatable {
    let id = UUID()
    var time: String
    var medicationName: String
    var amount: String
    var status: MedicationStatus
    var confidence: Double = 0.98
}

struct CompartmentSchedule: Identifiable, Equatable {
    let id: Int
    var day: String
    var medicationName: String
    var doseAmount: String = "1 tablet"
    var doseTime: String
    var status: MedicationStatus
    var history: [MedicationStatus] = []
}

struct RecentAlert: Identifiable, Equatable {
    let id = UUID()
    var title: String
    var detail: String
    var status: MedicationStatus
}

extension Color {
    static let bg = Color(hex: 0x0A0E1A)
    static let surface = Color(hex: 0x111827)
    static let surfaceHigh = Color(hex: 0x1C2537)
    static let border = Color(hex: 0x1F2D40)
    static let teal = Color(hex: 0x2DD4BF)
    static let tealDim = Color(hex: 0x0D3D36)
    static let tealGlow = Color(hex: 0x2DD4BF).opacity(0.15)
    static let red = Color(hex: 0xFF453A)
    static let redDim = Color(hex: 0x3D1515)
    static let amber = Color(hex: 0xFFB340)
    static let amberDim = Color(hex: 0x3D2A00)
    static let textPrimary = Color(hex: 0xF0F6FF)
    static let textSecondary = Color(hex: 0x8899AA)
    static let textMuted = Color(hex: 0x445566)

    static let medBackground = Color.bg
    static let medCard = Color.surfaceHigh
    static let medTeal = Color.teal
    static let medRed = Color.red
    static let medAmber = Color.amber
    static let medMuted = Color.textSecondary
    static let medStroke = Color.border

    init(hex: UInt, opacity: Double = 1) {
        self.init(
            .sRGB,
            red: Double((hex >> 16) & 0xFF) / 255,
            green: Double((hex >> 8) & 0xFF) / 255,
            blue: Double(hex & 0xFF) / 255,
            opacity: opacity
        )
    }
}

extension Font {
    static let medLargeTitle = Font.system(size: 34, weight: .bold, design: .rounded)
    static let medTitle1 = Font.system(size: 28, weight: .semibold, design: .default)
    static let medTitle2 = Font.system(size: 22, weight: .medium, design: .default)
    static let medHeadline = Font.system(size: 17, weight: .semibold, design: .default)
    static let medBody = Font.system(size: 16, weight: .regular, design: .default)
    static let medSubhead = Font.system(size: 15, weight: .regular, design: .default)
    static let medCaption = Font.system(size: 13, weight: .regular, design: .default)
    static let medMono = Font.system(size: 13, weight: .medium, design: .monospaced)
    static let medMetric = Font.system(size: 32, weight: .bold, design: .rounded).monospacedDigit()
}

struct PremiumBackground: View {
    var body: some View {
        Color.bg
            .overlay(
                RadialGradient(
                    colors: [Color(hex: 0x0D1F35), Color.bg],
                    center: .top,
                    startRadius: 12,
                    endRadius: 540
                )
            )
            .ignoresSafeArea()
    }
}

struct PressableScaleStyle: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .scaleEffect(configuration.isPressed ? 0.96 : 1)
            .animation(.spring(response: 0.25, dampingFraction: 0.72), value: configuration.isPressed)
    }
}

struct CountUpText: Animatable, View {
    var value: Double
    var suffix: String = ""
    var animatableData: Double {
        get { value }
        set { value = newValue }
    }

    var body: some View {
        Text("\(Int(value.rounded()))\(suffix)")
    }
}

extension View {
    func premiumCard(padding: CGFloat = 20, activeGlow: Bool = false) -> some View {
        self
            .padding(padding)
            .background(
                RoundedRectangle(cornerRadius: 16, style: .continuous)
                    .fill(Color.surfaceHigh)
                    .overlay(alignment: .top) {
                        Rectangle()
                            .fill(Color.white.opacity(0.03))
                            .frame(height: 1)
                            .clipShape(RoundedRectangle(cornerRadius: 16, style: .continuous))
                    }
            )
            .overlay(
                RoundedRectangle(cornerRadius: 16, style: .continuous)
                    .stroke(activeGlow ? Color.teal.opacity(0.45) : Color.border, lineWidth: 0.5)
            )
            .shadow(color: Color.teal.opacity(activeGlow ? 0.30 : 0.04), radius: activeGlow ? 12 : 20, y: activeGlow ? 0 : 8)
    }

    func stagedAppear(index: Int) -> some View {
        modifier(StagedAppearModifier(index: index))
    }
}

private struct StagedAppearModifier: ViewModifier {
    let index: Int
    @State private var visible = false

    func body(content: Content) -> some View {
        content
            .opacity(visible ? 1 : 0)
            .offset(y: visible ? 0 : 20)
            .onAppear {
                withAnimation(.spring(response: 0.6, dampingFraction: 0.82).delay(Double(index) * 0.05)) {
                    visible = true
                }
            }
    }
}
