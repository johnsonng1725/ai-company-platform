import SwiftData
import SwiftUI

private enum AppTab: String, CaseIterable, Identifiable {
    case home = "Home"
    case schedule = "Schedule"
    case reports = "Reports"
    case settings = "Settings"

    var id: String { rawValue }

    var icon: String {
        switch self {
        case .home: return "house.fill"
        case .schedule: return "calendar"
        case .reports: return "chart.bar.doc.horizontal"
        case .settings: return "gearshape.fill"
        }
    }
}

struct RootTabView: View {
    @Environment(\.modelContext) private var modelContext
    @EnvironmentObject private var authViewModel: AuthViewModel
    @StateObject private var bleManager = BLEManager()
    @StateObject private var dashboardViewModel = DashboardViewModel()
    @StateObject private var scheduleViewModel = ScheduleViewModel()
    @StateObject private var reportsViewModel = ReportsViewModel()
    @State private var selectedTab: AppTab = .home
    @State private var showConnectedBanner = false
    @Namespace private var tabNamespace

    var body: some View {
        ZStack(alignment: .bottom) {
            PremiumBackground()

            Group {
                switch selectedTab {
                case .home:
                    DashboardView(viewModel: dashboardViewModel)
                case .schedule:
                    ScheduleView(viewModel: scheduleViewModel)
                case .reports:
                    ReportsView(viewModel: reportsViewModel)
                case .settings:
                    SettingsView()
                }
            }
            .environmentObject(bleManager)
            .transition(.asymmetric(insertion: .move(edge: .trailing).combined(with: .opacity), removal: .opacity))
            .padding(.bottom, 96)

            floatingTabBar
        }
        .overlay(alignment: .top) {
            connectionBanner
                .padding(.horizontal, 20)
                .allowsHitTesting(false)
        }
        .preferredColorScheme(.dark)
        .onAppear {
            bleManager.requestNotificationPermission()
            dashboardViewModel.load(modelContext: modelContext)
            scheduleViewModel.update(compartments: dashboardViewModel.compartments)
            reportsViewModel.load(modelContext: modelContext)
        }
        .onChange(of: bleManager.lastEvent) { _, event in
            guard let event else { return }
            dashboardViewModel.applyEvent(event, modelContext: modelContext)
            scheduleViewModel.update(compartments: dashboardViewModel.compartments)
            reportsViewModel.load(modelContext: modelContext)
        }
        .onChange(of: bleManager.connectionState) { _, state in
            if state == .connected {
                withAnimation(.spring(response: 0.45, dampingFraction: 0.82)) {
                    showConnectedBanner = true
                }
                DispatchQueue.main.asyncAfter(deadline: .now() + 2) {
                    withAnimation(.easeOut(duration: 0.35)) {
                        showConnectedBanner = false
                    }
                }
            }
        }
    }

    @ViewBuilder
    private var connectionBanner: some View {
        if bleManager.connectionState != .connected || showConnectedBanner {
            ConnectionBanner(state: bleManager.connectionState)
                .padding(.top, 10)
                .transition(.move(edge: .top).combined(with: .opacity))
                .zIndex(10)
        }
    }

    private var floatingTabBar: some View {
        HStack(spacing: 6) {
            ForEach(AppTab.allCases) { tab in
                Button {
                    withAnimation(.spring(response: 0.42, dampingFraction: 0.78)) {
                        selectedTab = tab
                    }
                } label: {
                    HStack(spacing: 8) {
                        ZStack {
                            if selectedTab == tab {
                                Capsule()
                                    .fill(Color.tealDim)
                                    .frame(width: 36, height: 36)
                                    .matchedGeometryEffect(id: "active-pill", in: tabNamespace)
                            }
                            Image(systemName: tab.icon)
                                .font(.system(size: 17, weight: .semibold))
                                .foregroundStyle(selectedTab == tab ? Color.teal : Color.textMuted)
                                .frame(width: 36, height: 36)
                        }
                        .frame(width: 36, height: 36)
                        if selectedTab == tab {
                            Text(tab.rawValue)
                                .font(.medCaption.weight(.semibold))
                                .foregroundStyle(Color.teal)
                                .transition(.opacity.combined(with: .move(edge: .trailing)))
                        }
                    }
                    .padding(.trailing, selectedTab == tab ? 12 : 0)
                }
                .buttonStyle(PressableScaleStyle())
            }
        }
        .fixedSize(horizontal: false, vertical: true)
        .padding(8)
        .background(.ultraThinMaterial, in: Capsule())
        .background(Color.surfaceHigh.opacity(0.74), in: Capsule())
        .overlay(Capsule().stroke(Color.teal.opacity(0.3), lineWidth: 0.5))
        .shadow(color: Color.black.opacity(0.35), radius: 28, y: 16)
        .padding(.horizontal, 32)
        .padding(.bottom, 24)
    }
}

private struct ConnectionBanner: View {
    let state: BLEState
    @State private var shimmer = false

    var body: some View {
        HStack(spacing: 8) {
            Circle()
                .fill(state == .connected ? Color.teal : Color.amber)
                .frame(width: 8, height: 8)
                .scaleEffect(shimmer ? 1.25 : 1)
            Text(state == .connected ? "Connected" : "Connecting to MediGuard...")
                .font(.medCaption.weight(.semibold))
        }
        .foregroundStyle(state == .connected ? Color.teal : Color.amber)
        .padding(.horizontal, 16)
        .padding(.vertical, 10)
        .background(.ultraThinMaterial, in: Capsule())
        .background((state == .connected ? Color.tealDim : Color.amberDim).opacity(0.62), in: Capsule())
        .overlay(Capsule().stroke((state == .connected ? Color.teal : Color.amber).opacity(0.45), lineWidth: 0.5))
        .overlay {
            if state != .connected {
                LinearGradient(colors: [.clear, .white.opacity(0.18), .clear], startPoint: .leading, endPoint: .trailing)
                    .offset(x: shimmer ? 130 : -130)
                    .mask(Capsule())
            }
        }
        .onAppear {
            withAnimation(.easeInOut(duration: 1.2).repeatForever(autoreverses: true)) {
                shimmer = true
            }
        }
    }
}

#Preview {
    RootTabView()
        .modelContainer(for: [MedicationEvent.self, UserProfile.self, Medication.self], inMemory: true)
        .environmentObject(AuthViewModel())
}
