import SwiftData
import SwiftUI

struct SettingsView: View {
    @EnvironmentObject private var bleManager: BLEManager
    @EnvironmentObject private var authViewModel: AuthViewModel
    @Environment(\.modelContext) private var modelContext
    @Query(sort: \Medication.compartmentId) private var medications: [Medication]
    @State private var missedDoseAlerts = true
    @State private var urgentAlerts = true

    var body: some View {
        ScrollView(showsIndicators: false) {
            LazyVStack(alignment: .leading, spacing: 20) {
                titleBlock.stagedAppear(index: 0)
                accountSection.stagedAppear(index: 1)
                medicationsSection.stagedAppear(index: 2)
                notificationsSection.stagedAppear(index: 3)
                deviceSection.stagedAppear(index: 4)
                signOutButton.stagedAppear(index: 5)
            }
            .padding(.horizontal, 20)
            .padding(.top, 72)
            .padding(.bottom, 24)
        }
        .background(PremiumBackground())
    }

    private var titleBlock: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text("Care plan controls")
                .font(.medCaption)
                .foregroundStyle(Color.textMuted)
            Text("Settings")
                .font(.medLargeTitle)
                .foregroundStyle(Color.textPrimary)
        }
    }

    private var accountSection: some View {
        groupedSection(title: "Account") {
            if let user = authViewModel.currentUser {
                infoRow(label: "Name", value: user.name)
                divider
                infoRow(label: "Email", value: user.email)
                divider
                infoRow(label: "Patient", value: user.patientName)
            }
        }
    }

    private var medicationsSection: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack {
                Text("Medications")
                    .font(.medTitle2)
                    .foregroundStyle(Color.textPrimary)
                Spacer()
                Button { addMedication() } label: {
                    Image(systemName: "plus")
                        .font(.system(size: 15, weight: .bold))
                        .foregroundStyle(Color.bg)
                        .frame(width: 34, height: 34)
                        .background(Color.teal)
                        .clipShape(Circle())
                }
                .buttonStyle(PressableScaleStyle())
            }

            if medications.isEmpty {
                Text("No medications added yet. Tap + to add one.")
                    .font(.medBody)
                    .foregroundStyle(Color.textMuted)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .premiumCard()
            } else {
                VStack(spacing: 0) {
                    ForEach(medications) { med in
                        MedicationRow(medication: med)
                        if med.id != medications.last?.id {
                            divider
                        }
                    }
                }
                .premiumCard()
            }
        }
    }

    private var notificationsSection: some View {
        groupedSection(title: "Notifications") {
            Toggle("Missed dose notifications", isOn: $missedDoseAlerts)
            divider
            Toggle("Urgent consecutive-miss alert", isOn: $urgentAlerts)
        }
        .tint(Color.teal)
    }

    private var deviceSection: some View {
        groupedSection(title: "Device") {
            HStack(spacing: 14) {
                ZStack {
                    Circle()
                        .fill(bleManager.isConnected ? Color.tealDim : Color.amberDim)
                    Image(systemName: "antenna.radiowaves.left.and.right")
                        .foregroundStyle(bleManager.isConnected ? Color.teal : Color.amber)
                }
                .frame(width: 44, height: 44)

                VStack(alignment: .leading, spacing: 4) {
                    Text(bleManager.isConnected ? "MediGuard connected" : "MediGuard searching")
                        .font(.medHeadline)
                        .foregroundStyle(Color.textPrimary)
                    Text(bleManager.statusMessage)
                        .font(.medCaption)
                        .foregroundStyle(Color.textSecondary)
                }
                Spacer()
            }

            Button { bleManager.startScanning() } label: {
                Text("Pair Device")
                    .font(.medHeadline)
                    .foregroundStyle(Color.bg)
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, 14)
                    .background(Color.teal)
                    .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
            }
            .buttonStyle(PressableScaleStyle())
        }
    }

    private var signOutButton: some View {
        Button { authViewModel.logout() } label: {
            Text("Sign out")
                .font(.medHeadline)
                .foregroundStyle(Color.red)
                .frame(maxWidth: .infinity)
                .padding(.vertical, 16)
                .background(Color.redDim)
                .clipShape(RoundedRectangle(cornerRadius: 16, style: .continuous))
                .overlay(
                    RoundedRectangle(cornerRadius: 16, style: .continuous)
                        .stroke(Color.red.opacity(0.3), lineWidth: 0.5)
                )
        }
        .buttonStyle(PressableScaleStyle())
    }

    private func addMedication() {
        let nextId = (medications.map(\.compartmentId).max() ?? -1) + 1
        let days = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
        let day = days[min(nextId, days.count - 1)]
        let med = Medication(compartmentId: nextId, name: "New Medication", dosage: "1 tablet", scheduledTime: "08:00", dayOfWeek: day)
        modelContext.insert(med)
        try? modelContext.save()
    }

    private func groupedSection<Content: View>(title: String, @ViewBuilder content: () -> Content) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(title)
                .font(.medTitle2)
                .foregroundStyle(Color.textPrimary)
            VStack(alignment: .leading, spacing: 14) {
                content()
            }
            .premiumCard()
        }
    }

    private func infoRow(label: String, value: String) -> some View {
        HStack {
            Text(label)
                .font(.medCaption)
                .foregroundStyle(Color.textMuted)
            Spacer()
            Text(value)
                .font(.medBody)
                .foregroundStyle(Color.textPrimary)
        }
    }

    private var divider: some View {
        Rectangle()
            .fill(Color.border)
            .frame(height: 0.5)
    }
}

private struct MedicationRow: View {
    @Environment(\.modelContext) private var modelContext
    @Bindable var medication: Medication

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack {
                Text("Compartment \(medication.compartmentId)")
                    .font(.medCaption.weight(.bold))
                    .foregroundStyle(Color.teal)
                Spacer()
                Button {
                    modelContext.delete(medication)
                    try? modelContext.save()
                } label: {
                    Image(systemName: "trash")
                        .font(.system(size: 13))
                        .foregroundStyle(Color.red.opacity(0.7))
                }
            }
            HStack(spacing: 12) {
                TextField("Medication name", text: $medication.name)
                TextField("Dosage", text: $medication.dosage)
                    .multilineTextAlignment(.trailing)
            }
            .font(.medBody)
            .foregroundStyle(Color.textPrimary)
            HStack {
                TextField("HH:MM", text: $medication.scheduledTime)
                    .font(.medMono)
                    .foregroundStyle(Color.textSecondary)
                    .keyboardType(.numbersAndPunctuation)
                    .frame(maxWidth: 80)
                Spacer()
                TextField("DAY", text: $medication.dayOfWeek)
                    .font(.medCaption.weight(.semibold))
                    .foregroundStyle(Color.teal)
                    .multilineTextAlignment(.trailing)
                    .textInputAutocapitalization(.characters)
                    .frame(maxWidth: 60)
            }
        }
        .padding(.vertical, 14)
    }
}

#Preview {
    SettingsView()
        .environmentObject(BLEManager())
        .environmentObject(AuthViewModel())
        .modelContainer(for: [MedicationEvent.self, UserProfile.self, Medication.self], inMemory: true)
}
