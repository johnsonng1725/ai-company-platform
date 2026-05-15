import SwiftUI

struct DoseRowView: View {
    var dose: DoseSlot
    var isHighlighted = false
    @State private var expanded = false
    @State private var badgeScale = 0.88

    var body: some View {
        VStack(spacing: 0) {
            Button {
                withAnimation(.spring(response: 0.45, dampingFraction: 0.78)) {
                    expanded.toggle()
                }
            } label: {
                HStack(spacing: 14) {
                    timeBadge
                    VStack(alignment: .leading, spacing: 4) {
                        Text(dose.medicationName)
                            .font(.medHeadline)
                            .foregroundStyle(Color.textPrimary)
                        Text(dose.amount)
                            .font(.medCaption)
                            .foregroundStyle(Color.textSecondary)
                    }
                    Spacer(minLength: 8)
                    statusPill
                        .scaleEffect(badgeScale)
                }
                .contentShape(Rectangle())
                .padding(.vertical, 14)
            }
            .buttonStyle(PressableScaleStyle())

            if expanded {
                HStack(spacing: 12) {
                    Label("Confidence \(Int(dose.confidence * 100))%", systemImage: "waveform.path.ecg")
                    Spacer()
                    Label("ADC stable", systemImage: "sensor.tag.radiowaves.forward")
                }
                .font(.medMono)
                .foregroundStyle(Color.textSecondary)
                .padding(.bottom, 14)
                .transition(.opacity.combined(with: .move(edge: .top)))
            }
        }
        .padding(.horizontal, 2)
        .background(isHighlighted ? Color.tealGlow : Color.clear)
        .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
        .onAppear {
            withAnimation(.spring(response: 0.35, dampingFraction: 0.58).delay(0.1)) {
                badgeScale = 1
            }
        }
        .onChange(of: dose.status) {
            badgeScale = 0.82
            withAnimation(.spring(response: 0.38, dampingFraction: 0.54)) {
                badgeScale = 1
            }
        }
    }

    private var timeBadge: some View {
        Text(dose.time)
            .font(.medMono)
            .foregroundStyle(dose.status == .taken ? Color.bg : Color.teal)
            .frame(width: 56, height: 44)
            .background(dose.status == .taken ? Color.teal : Color.clear)
            .overlay(
                Circle()
                    .stroke(dose.status == .missed ? Color.red : Color.teal, lineWidth: 1)
            )
            .clipShape(Circle())
    }

    private var statusPill: some View {
        HStack(spacing: 6) {
            Image(systemName: dose.status == .dueSoon ? "clock.fill" : dose.status.symbol)
                .font(.system(size: 11, weight: .bold))
            Text(dose.status.label)
                .font(.medCaption.weight(.semibold))
        }
        .foregroundStyle(dose.status.color)
        .padding(.horizontal, 10)
        .padding(.vertical, 7)
        .background(dose.status.dimColor)
        .clipShape(RoundedRectangle(cornerRadius: 8, style: .continuous))
    }
}

#Preview {
    ZStack {
        PremiumBackground()
        VStack {
            DoseRowView(dose: DoseSlot(time: "08:00", medicationName: "Metformin", amount: "500 mg", status: .taken))
            DoseRowView(dose: DoseSlot(time: "21:00", medicationName: "Lisinopril", amount: "10 mg", status: .missed))
        }
        .premiumCard()
        .padding()
    }
}
