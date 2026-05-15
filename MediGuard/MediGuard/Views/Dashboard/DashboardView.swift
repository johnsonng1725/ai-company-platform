import SwiftUI

struct DashboardView: View {
    @EnvironmentObject private var bleManager: BLEManager
    @EnvironmentObject private var authViewModel: AuthViewModel
    @ObservedObject var viewModel: DashboardViewModel
    @State private var alertAppeared = false

    private var dateText: String {
        Date().formatted(.dateTime.weekday(.wide).month(.abbreviated).day())
    }

    var body: some View {
        ScrollView(showsIndicators: false) {
            LazyVStack(alignment: .leading, spacing: 20) {
                header
                    .stagedAppear(index: 0)

                HStack(spacing: 12) {
                    StatCardView(title: "Adherence", value: viewModel.adherencePercent, suffix: "%", trend: "+6% vs last week", icon: "heart.text.square.fill", color: .teal)
                    StatCardView(title: "Streak", value: viewModel.currentStreak, trend: "+2 days", icon: "flame.fill", color: .amber)
                    StatCardView(title: "Missed", value: viewModel.missedThisWeek, trend: "-2 doses", icon: "exclamationmark.triangle.fill", color: .red, isPositive: false)
                }
                .stagedAppear(index: 1)

                sectionHeader("Today's Schedule", subtitle: dateText)
                    .stagedAppear(index: 2)

                VStack(spacing: 0) {
                    ForEach(Array(viewModel.todayDoses.enumerated()), id: \.element.id) { index, dose in
                        DoseRowView(dose: dose, isHighlighted: viewModel.flashedCompartmentId == index)
                        if index != viewModel.todayDoses.count - 1 {
                            Rectangle()
                                .fill(Color.border)
                                .frame(height: 0.5)
                                .padding(.leading, 72)
                        }
                    }
                }
                .premiumCard()
                .stagedAppear(index: 3)

                sectionHeader("Adherence This Week", subtitle: "Live from compartment events")
                    .stagedAppear(index: 4)

                AdherenceChartView(values: viewModel.weeklyAdherence)
                    .stagedAppear(index: 5)

                CameraStatusView(isLidOpen: viewModel.isLidOpen)
                    .stagedAppear(index: 6)

                sectionHeader("Recent Alerts", subtitle: "Last 3 care events")
                    .stagedAppear(index: 7)

                VStack(spacing: 12) {
                    ForEach(Array(viewModel.recentAlerts.enumerated()), id: \.element.id) { index, alert in
                        AlertRow(alert: alert)
                            .offset(x: alertAppeared ? 0 : 80)
                            .opacity(alertAppeared ? 1 : 0)
                            .animation(.spring(response: 0.6, dampingFraction: 0.82).delay(Double(index) * 0.08), value: alertAppeared)
                    }
                }
                .onAppear { alertAppeared = true }
            }
            .padding(.horizontal, 20)
            .padding(.top, 72)
            .padding(.bottom, 20)
        }
        .background(PremiumBackground())
    }

    private var header: some View {
        HStack(alignment: .center, spacing: 16) {
            VStack(alignment: .leading, spacing: 5) {
                Text("Good morning 👋")
                    .font(.medCaption)
                    .foregroundStyle(Color.textMuted)
                Text("MediGuard")
                    .font(.medLargeTitle)
                    .foregroundStyle(Color.textPrimary)
            }

            Spacer()

            HStack(spacing: 10) {
                let patientName = authViewModel.currentUser?.patientName ?? "Patient"
                ZStack {
                    Circle()
                        .fill(Color.tealDim)
                    Text(String(patientName.prefix(1)).uppercased())
                        .font(.medHeadline)
                        .foregroundStyle(Color.teal)
                }
                .frame(width: 38, height: 38)

                VStack(alignment: .leading, spacing: 2) {
                    Text(patientName)
                        .font(.medCaption.weight(.semibold))
                        .foregroundStyle(Color.textPrimary)
                    Text("MediGuard Box")
                        .font(.caption2)
                        .foregroundStyle(Color.textSecondary)
                }

                Circle()
                    .fill(bleManager.isConnected ? Color.green : Color.amber)
                    .frame(width: 8, height: 8)
                    .shadow(color: bleManager.isConnected ? Color.green.opacity(0.4) : .clear, radius: 8)
            }
            .padding(.horizontal, 12)
            .padding(.vertical, 9)
            .background(Color.surfaceHigh.opacity(0.78), in: Capsule())
            .overlay(Capsule().stroke(Color.border, lineWidth: 0.5))
        }
    }

    private func sectionHeader(_ title: String, subtitle: String) -> some View {
        HStack(alignment: .lastTextBaseline) {
            Text(title)
                .font(.medTitle2)
                .foregroundStyle(Color.textPrimary)
            Spacer()
            Text(subtitle)
                .font(.medCaption)
                .foregroundStyle(Color.textMuted)
        }
    }
}

private struct AlertRow: View {
    let alert: RecentAlert

    var body: some View {
        HStack(spacing: 13) {
            RoundedRectangle(cornerRadius: 4, style: .continuous)
                .fill(alert.status.color)
                .frame(width: 4)

            ZStack {
                Circle()
                    .fill(alert.status.dimColor)
                Image(systemName: alert.status.symbol)
                    .font(.system(size: 12, weight: .bold))
                    .foregroundStyle(alert.status.color)
            }
            .frame(width: 28, height: 28)

            Text(alert.title)
                .font(.medBody)
                .foregroundStyle(Color.textPrimary)
                .lineLimit(2)

            Spacer()

            Text(alert.detail)
                .font(.medCaption)
                .foregroundStyle(Color.textMuted)
                .multilineTextAlignment(.trailing)
        }
        .frame(minHeight: 58)
        .premiumCard(padding: 14)
    }
}

#Preview {
    DashboardView(viewModel: DashboardViewModel())
        .environmentObject(BLEManager())
        .environmentObject(AuthViewModel())
}
