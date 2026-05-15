import SwiftUI

struct CameraStatusView: View {
    var isLidOpen: Bool
    @State private var pulse = false

    var body: some View {
        HStack(spacing: 16) {
            ZStack {
                Circle()
                    .fill(isLidOpen ? Color.tealDim : Color.surface)
                    .frame(width: 48, height: 48)
                Image(systemName: isLidOpen ? "camera.fill" : "camera.slash")
                    .font(.system(size: 21, weight: .semibold))
                    .foregroundStyle(isLidOpen ? Color.teal : Color.textMuted)
                    .scaleEffect(isLidOpen && pulse ? 1.08 : 1)
            }

            VStack(alignment: .leading, spacing: 5) {
                Text(isLidOpen ? "Face detection active" : "Camera offline")
                    .font(.medHeadline)
                    .foregroundStyle(Color.textPrimary)
                Text(isLidOpen ? "Lid open · identity check running" : "Box closed · sensor standby")
                    .font(.medCaption)
                    .foregroundStyle(Color.textSecondary)
            }

            Spacer()

            Circle()
                .fill(isLidOpen ? Color.green : Color.textMuted)
                .frame(width: 11, height: 11)
                .scaleEffect(isLidOpen && pulse ? 1.3 : 1)
                .shadow(color: isLidOpen ? Color.green.opacity(0.45) : .clear, radius: 10)
        }
        .premiumCard(activeGlow: isLidOpen)
        .onAppear {
            withAnimation(.easeInOut(duration: 1.2).repeatForever(autoreverses: true)) {
                pulse = true
            }
        }
    }
}

#Preview {
    ZStack {
        PremiumBackground()
        VStack {
            CameraStatusView(isLidOpen: true)
            CameraStatusView(isLidOpen: false)
        }
        .padding()
    }
}
