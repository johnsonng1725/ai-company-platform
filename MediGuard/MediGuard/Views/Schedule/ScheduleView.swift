import SwiftUI

struct ScheduleView: View {
    @ObservedObject var viewModel: ScheduleViewModel
    @State private var selectedDay = "MON"
    private let days = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]

    private var selectedCompartments: [CompartmentSchedule] {
        viewModel.compartments.filter { $0.day == selectedDay }
    }

    var body: some View {
        ScrollView(showsIndicators: false) {
            LazyVStack(alignment: .leading, spacing: 20) {
                titleBlock
                    .stagedAppear(index: 0)
                weekSelector
                    .stagedAppear(index: 1)

                if selectedCompartments.isEmpty {
                    emptyState
                        .stagedAppear(index: 2)
                } else {
                    VStack(spacing: 12) {
                        ForEach(Array(selectedCompartments.enumerated()), id: \.element.id) { index, compartment in
                            compartmentRow(compartment)
                                .stagedAppear(index: index + 2)
                        }
                    }
                }
            }
            .padding(.horizontal, 20)
            .padding(.top, 72)
            .padding(.bottom, 24)
        }
        .background(PremiumBackground())
        .sheet(item: $viewModel.selectedCompartment) { compartment in
            historySheet(compartment)
                .presentationDetents([.medium])
                .presentationDragIndicator(.visible)
        }
    }

    private var titleBlock: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text("Weekly plan")
                .font(.medCaption)
                .foregroundStyle(Color.textMuted)
            Text("Schedule")
                .font(.medLargeTitle)
                .foregroundStyle(Color.textPrimary)
        }
    }

    private var weekSelector: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 10) {
                ForEach(days, id: \.self) { day in
                    Button {
                        withAnimation(.spring(response: 0.4, dampingFraction: 0.78)) {
                            selectedDay = day
                        }
                    } label: {
                        Text(day)
                            .font(.medCaption.weight(.semibold))
                            .foregroundStyle(selectedDay == day ? Color.bg : Color.textSecondary)
                            .frame(width: 58, height: 38)
                            .background(selectedDay == day ? Color.teal : Color.surfaceHigh)
                            .clipShape(Capsule())
                            .overlay(Capsule().stroke(selectedDay == day ? Color.teal : Color.border, lineWidth: 0.5))
                            .shadow(color: selectedDay == day ? Color.teal.opacity(0.3) : .clear, radius: 12)
                    }
                    .buttonStyle(PressableScaleStyle())
                }
            }
        }
    }

    private func compartmentRow(_ compartment: CompartmentSchedule) -> some View {
        Button {
            viewModel.select(compartment)
        } label: {
            HStack(spacing: 16) {
                ZStack {
                    Circle()
                        .fill(compartment.status.dimColor)
                    Image(systemName: compartment.status.symbol)
                        .font(.system(size: 15, weight: .bold))
                        .foregroundStyle(compartment.status.color)
                }
                .frame(width: 46, height: 46)

                VStack(alignment: .leading, spacing: 5) {
                    Text(compartment.medicationName)
                        .font(.medHeadline)
                        .foregroundStyle(Color.textPrimary)
                    Text("\(compartment.doseAmount) · \(compartment.day) compartment")
                        .font(.medCaption)
                        .foregroundStyle(Color.textSecondary)
                }

                Spacer()

                VStack(alignment: .trailing, spacing: 5) {
                    Text(compartment.doseTime)
                        .font(.medMono)
                        .foregroundStyle(Color.textPrimary)
                    Text(compartment.status.label)
                        .font(.medCaption)
                        .foregroundStyle(compartment.status.color)
                }
            }
            .premiumCard()
        }
        .buttonStyle(PressableScaleStyle())
    }

    private var emptyState: some View {
        VStack(spacing: 16) {
            ZStack {
                Circle()
                    .fill(Color.tealDim)
                    .frame(width: 82, height: 82)
                Image(systemName: "calendar.badge.checkmark")
                    .font(.system(size: 34, weight: .semibold))
                    .foregroundStyle(Color.teal)
            }
            Text("No doses scheduled")
                .font(.medTitle2)
                .foregroundStyle(Color.textPrimary)
            Text("This day is clear for Dad’s medication plan.")
                .font(.medSubhead)
                .foregroundStyle(Color.textSecondary)
                .multilineTextAlignment(.center)
        }
        .frame(maxWidth: .infinity)
        .premiumCard()
    }

    private func historySheet(_ compartment: CompartmentSchedule) -> some View {
        ZStack {
            PremiumBackground()
            VStack(alignment: .leading, spacing: 18) {
                Text("\(compartment.day) · \(compartment.medicationName)")
                    .font(.medTitle2)
                    .foregroundStyle(Color.textPrimary)
                Text("\(compartment.doseAmount) at \(compartment.doseTime)")
                    .font(.medSubhead)
                    .foregroundStyle(Color.textSecondary)

                ForEach(Array(compartment.history.enumerated()), id: \.offset) { index, status in
                    HStack {
                        Text(index == 0 ? "Latest event" : "Prior event \(index)")
                            .font(.medBody)
                            .foregroundStyle(Color.textPrimary)
                        Spacer()
                        Label(status.label, systemImage: status.symbol)
                            .font(.medCaption.weight(.semibold))
                            .foregroundStyle(status.color)
                    }
                    .premiumCard(padding: 14)
                }
                Spacer()
            }
            .padding(20)
        }
    }
}

#Preview {
    ScheduleView(viewModel: ScheduleViewModel())
}
