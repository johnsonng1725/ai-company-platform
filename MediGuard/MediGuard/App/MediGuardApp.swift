import SwiftData
import SwiftUI

@main
struct MediGuardApp: App {
    @StateObject private var authViewModel = AuthViewModel()

    var body: some Scene {
        WindowGroup {
            ContentGate()
                .modelContainer(for: [MedicationEvent.self, UserProfile.self, Medication.self])
                .environmentObject(authViewModel)
        }
    }
}

private struct ContentGate: View {
    @EnvironmentObject private var authViewModel: AuthViewModel
    @Environment(\.modelContext) private var modelContext

    var body: some View {
        Group {
            if authViewModel.isSignedIn {
                RootTabView()
            } else {
                AuthView()
            }
        }
        .onAppear {
            authViewModel.configure(modelContext: modelContext)
        }
    }
}
