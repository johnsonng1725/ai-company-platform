import Foundation
import SwiftData

enum AuthError: LocalizedError {
    case emailTaken, notFound, wrongPassword, emptyFields

    var errorDescription: String? {
        switch self {
        case .emailTaken: return "An account with this email already exists."
        case .notFound: return "No account found with this email."
        case .wrongPassword: return "Incorrect password."
        case .emptyFields: return "Please fill in all fields."
        }
    }
}

@MainActor
final class AuthViewModel: ObservableObject {
    @Published var currentUser: UserProfile?
    @Published var isSignedIn = false

    private var modelContext: ModelContext?

    func configure(modelContext: ModelContext) {
        self.modelContext = modelContext
        if let user = (try? modelContext.fetch(FetchDescriptor<UserProfile>()))?.first {
            currentUser = user
            isSignedIn = true
        }
    }

    func signUp(name: String, email: String, password: String, patientName: String) throws {
        guard let ctx = modelContext else { return }
        guard !name.isBlank, !email.isBlank, !password.isBlank, !patientName.isBlank else {
            throw AuthError.emptyFields
        }
        let existing = (try? ctx.fetch(FetchDescriptor<UserProfile>(
            predicate: #Predicate { $0.email == email }
        ))) ?? []
        guard existing.isEmpty else { throw AuthError.emailTaken }
        let user = UserProfile(name: name, email: email, passwordHash: password.sha256Hash, patientName: patientName)
        ctx.insert(user)
        try ctx.save()
        currentUser = user
        isSignedIn = true
    }

    func login(email: String, password: String) throws {
        guard let ctx = modelContext else { return }
        guard !email.isBlank, !password.isBlank else { throw AuthError.emptyFields }
        let users = (try? ctx.fetch(FetchDescriptor<UserProfile>(
            predicate: #Predicate { $0.email == email }
        ))) ?? []
        guard let user = users.first else { throw AuthError.notFound }
        guard user.passwordHash == password.sha256Hash else { throw AuthError.wrongPassword }
        currentUser = user
        isSignedIn = true
    }

    func logout() {
        currentUser = nil
        isSignedIn = false
    }
}
