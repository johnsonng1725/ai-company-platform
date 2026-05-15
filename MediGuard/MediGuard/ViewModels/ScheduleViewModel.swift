import Foundation

@MainActor
final class ScheduleViewModel: ObservableObject {
    @Published var compartments: [CompartmentSchedule] = []
    @Published var selectedCompartment: CompartmentSchedule?

    func update(compartments: [CompartmentSchedule]) {
        self.compartments = compartments
        if let sel = selectedCompartment,
           let refreshed = compartments.first(where: { $0.id == sel.id }) {
            selectedCompartment = refreshed
        }
    }

    func select(_ compartment: CompartmentSchedule) {
        selectedCompartment = compartment
    }
}
