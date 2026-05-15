import SwiftUI

struct ReportsView: View {
    @Environment(\.modelContext) private var modelContext
    @ObservedObject var viewModel: ReportsViewModel

    private let columns = Array(repeating: GridItem(.flexible(), spacing: 9), count: 7)

    var body: some View {
        ScrollView(showsIndicators: false) {
            LazyVStack(alignment: .leading, spacing: 20) {
                titleBlock
                    .stagedAppear(index: 0)
                monthSelector
                    .stagedAppear(index: 1)
                calendarCard
                    .stagedAppear(index: 2)
                summaryStats
                    .stagedAppear(index: 3)
                shareButton
                    .stagedAppear(index: 4)
            }
            .padding(.horizontal, 20)
            .padding(.top, 72)
            .padding(.bottom, 24)
        }
        .background(PremiumBackground())
        .onAppear {
            viewModel.load(modelContext: modelContext)
        }
    }

    private var titleBlock: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text("Doctor-ready insights")
                .font(.medCaption)
                .foregroundStyle(Color.textMuted)
            Text("Reports")
                .font(.medLargeTitle)
                .foregroundStyle(Color.textPrimary)
        }
    }

    private var monthSelector: some View {
        HStack {
            Button {} label: {
                Image(systemName: "chevron.left")
                    .frame(width: 38, height: 38)
            }
            .buttonStyle(PressableScaleStyle())

            Spacer()
            Text(Date().formatted(.dateTime.month(.wide).year()))
                .font(.medTitle2)
                .foregroundStyle(Color.textPrimary)
            Spacer()

            Button {} label: {
                Image(systemName: "chevron.right")
                    .frame(width: 38, height: 38)
            }
            .buttonStyle(PressableScaleStyle())
        }
        .foregroundStyle(Color.teal)
        .premiumCard(padding: 12)
    }

    private var calendarCard: some View {
        VStack(spacing: 14) {
            HStack {
                ForEach(Array(["M", "T", "W", "T", "F", "S", "S"].enumerated()), id: \.offset) { _, day in
                    Text(day)
                        .font(.medCaption.weight(.semibold))
                        .foregroundStyle(Color.textMuted)
                        .frame(maxWidth: .infinity)
                }
            }

            LazyVGrid(columns: columns, spacing: 9) {
                ForEach(viewModel.calendarDays) { day in
                    Text("\(day.dayNumber)")
                        .font(.medMono)
                        .foregroundStyle(day.status == .upcoming ? Color.textMuted : Color.bg)
                        .frame(maxWidth: .infinity)
                        .aspectRatio(1, contentMode: .fit)
                        .background(calendarColor(for: day.status))
                        .clipShape(Circle())
                        .shadow(color: day.status == .taken ? Color.teal.opacity(0.25) : .clear, radius: 8)
                }
            }
        }
        .premiumCard()
    }

    private var summaryStats: some View {
        VStack(spacing: 12) {
            ForEach(Array(viewModel.weekSummaries.enumerated()), id: \.element.id) { index, summary in
                VStack(alignment: .leading, spacing: 9) {
                    HStack {
                        Text(summary.title)
                            .font(.medHeadline)
                            .foregroundStyle(Color.textPrimary)
                        Spacer()
                        Text("\(summary.percent)%")
                            .font(.medMono)
                            .foregroundStyle(summary.percent >= 85 ? Color.teal : Color.amber)
                    }
                    GeometryReader { proxy in
                        ZStack(alignment: .leading) {
                            Capsule().fill(Color.surface)
                            Capsule()
                                .fill(summary.percent >= 85 ? Color.teal : Color.amber)
                                .frame(width: proxy.size.width * CGFloat(summary.percent) / 100)
                                .shadow(color: Color.teal.opacity(index == 0 ? 0.24 : 0), radius: 10)
                        }
                    }
                    .frame(height: 10)
                }
                .premiumCard(padding: 16)
            }
        }
    }

    private var shareButton: some View {
        ShareLink(item: viewModel.generateReport()) {
            HStack {
                Image(systemName: "square.and.arrow.up")
                Text("Share with Doctor")
            }
            .font(.medHeadline)
            .foregroundStyle(Color.bg)
            .frame(maxWidth: .infinity)
            .padding(.vertical, 16)
            .background(Color.teal)
            .clipShape(RoundedRectangle(cornerRadius: 16, style: .continuous))
            .shadow(color: Color.teal.opacity(0.3), radius: 12)
        }
        .buttonStyle(PressableScaleStyle())
    }

    private func calendarColor(for status: MedicationStatus) -> Color {
        switch status {
        case .taken: return .teal
        case .dueSoon: return .amber
        case .missed, .notTaken: return .red
        case .upcoming: return .surface
        }
    }
}

#Preview {
    ReportsView(viewModel: ReportsViewModel())
        .modelContainer(for: MedicationEvent.self, inMemory: true)
}
