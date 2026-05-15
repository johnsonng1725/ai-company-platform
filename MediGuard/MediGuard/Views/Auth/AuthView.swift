import SwiftUI

struct AuthView: View {
    @EnvironmentObject private var authViewModel: AuthViewModel
    @State private var mode: Mode = .login
    @State private var name = ""
    @State private var email = ""
    @State private var password = ""
    @State private var patientName = ""
    @State private var errorMessage: String?
    @State private var isLoading = false

    private enum Mode { case login, signUp }

    var body: some View {
        ZStack {
            PremiumBackground()
            ScrollView(showsIndicators: false) {
                VStack(spacing: 28) {
                    logoBlock.padding(.top, 80)
                    modeToggle
                    fields
                    if let errorMessage {
                        Text(errorMessage)
                            .font(.medCaption)
                            .foregroundStyle(Color.red)
                            .multilineTextAlignment(.center)
                            .transition(.opacity)
                    }
                    submitButton
                }
                .padding(.horizontal, 24)
                .padding(.bottom, 48)
                .animation(.spring(response: 0.4, dampingFraction: 0.78), value: mode)
            }
        }
    }

    private var logoBlock: some View {
        VStack(spacing: 10) {
            ZStack {
                Circle()
                    .fill(Color.tealDim)
                    .frame(width: 80, height: 80)
                Image(systemName: "cross.case.fill")
                    .font(.system(size: 36, weight: .semibold))
                    .foregroundStyle(Color.teal)
            }
            Text("MediGuard")
                .font(.medLargeTitle)
                .foregroundStyle(Color.textPrimary)
            Text(mode == .login ? "Welcome back" : "Create your account")
                .font(.medSubhead)
                .foregroundStyle(Color.textSecondary)
                .animation(nil, value: mode)
        }
    }

    private var modeToggle: some View {
        HStack(spacing: 0) {
            ForEach([Mode.login, Mode.signUp], id: \.hashValue) { m in
                Button {
                    withAnimation(.spring(response: 0.38, dampingFraction: 0.78)) {
                        mode = m
                        errorMessage = nil
                    }
                } label: {
                    Text(m == .login ? "Log in" : "Sign up")
                        .font(.medCaption.weight(.semibold))
                        .foregroundStyle(mode == m ? Color.bg : Color.textSecondary)
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 10)
                        .background(mode == m ? Color.teal : .clear, in: Capsule())
                }
            }
        }
        .padding(4)
        .background(Color.surface, in: Capsule())
        .overlay(Capsule().stroke(Color.border, lineWidth: 0.5))
    }

    @ViewBuilder
    private var fields: some View {
        VStack(spacing: 14) {
            if mode == .signUp {
                AuthField(label: "Your name", text: $name, icon: "person")
                    .transition(.move(edge: .top).combined(with: .opacity))
                AuthField(label: "Patient name (e.g. Dad)", text: $patientName, icon: "heart")
                    .transition(.move(edge: .top).combined(with: .opacity))
            }
            AuthField(label: "Email", text: $email, icon: "envelope", keyboardType: .emailAddress)
            AuthField(label: "Password", text: $password, icon: "lock", isSecure: true)
        }
    }

    private var submitButton: some View {
        Button { submit() } label: {
            ZStack {
                if isLoading {
                    ProgressView().tint(Color.bg)
                } else {
                    Text(mode == .login ? "Log in" : "Create account")
                        .font(.medHeadline)
                        .foregroundStyle(Color.bg)
                }
            }
            .frame(maxWidth: .infinity)
            .padding(.vertical, 16)
            .background(Color.teal)
            .clipShape(RoundedRectangle(cornerRadius: 16, style: .continuous))
            .shadow(color: Color.teal.opacity(0.3), radius: 12)
        }
        .buttonStyle(PressableScaleStyle())
    }

    private func submit() {
        errorMessage = nil
        isLoading = true
        do {
            if mode == .signUp {
                try authViewModel.signUp(name: name, email: email, password: password, patientName: patientName)
            } else {
                try authViewModel.login(email: email, password: password)
            }
        } catch {
            errorMessage = error.localizedDescription
        }
        isLoading = false
    }
}

private struct AuthField: View {
    let label: String
    @Binding var text: String
    let icon: String
    var keyboardType: UIKeyboardType = .default
    var isSecure = false

    var body: some View {
        HStack(spacing: 12) {
            Image(systemName: icon)
                .foregroundStyle(Color.textMuted)
                .frame(width: 20)
            Group {
                if isSecure {
                    SecureField(label, text: $text)
                } else {
                    TextField(label, text: $text)
                        .keyboardType(keyboardType)
                        .autocorrectionDisabled()
                        .textInputAutocapitalization(keyboardType == .emailAddress ? .never : .words)
                }
            }
            .font(.medBody)
            .foregroundStyle(Color.textPrimary)
        }
        .padding(.horizontal, 16)
        .padding(.vertical, 14)
        .background(Color.surface, in: RoundedRectangle(cornerRadius: 12, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 12, style: .continuous)
                .stroke(Color.border, lineWidth: 0.5)
        )
    }
}
