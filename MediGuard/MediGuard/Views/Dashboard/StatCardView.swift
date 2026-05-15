import SwiftUI

struct StatCardView: View {
    var title: String
    var value: Int
    var suffix: String = ""
    var trend: String
    var icon: String
    var color: Color
    var isPositive = true
    @State private var animatedValue = 0.0

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack {
                Text(title)
                    .font(.medCaption)
                    .foregroundStyle(Color.textMuted)
                    .lineLimit(1)
                Spacer()
                Image(systemName: icon)
                    .font(.system(size: 18, weight: .semibold))
                    .foregroundStyle(color.opacity(0.3))
            }

            CountUpText(value: animatedValue, suffix: suffix)
                .font(.medMetric)
                .foregroundStyle(color)
                .minimumScaleFactor(0.72)
                .lineLimit(1)

            HStack(spacing: 5) {
                Image(systemName: isPositive ? "arrow.up.right" : "arrow.down.right")
                Text(trend)
            }
            .font(.medCaption.weight(.semibold))
            .foregroundStyle(isPositive ? Color.teal : Color.red)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .premiumCard(padding: 16)
        .onAppear {
            withAnimation(.spring(response: 0.8, dampingFraction: 0.78).delay(0.15)) {
                animatedValue = Double(value)
            }
        }
        .onChange(of: value) { _, newValue in
            withAnimation(.spring(response: 0.65, dampingFraction: 0.8)) {
                animatedValue = Double(newValue)
            }
        }
    }
}

#Preview {
    ZStack {
        PremiumBackground()
        HStack {
            StatCardView(title: "Adherence", value: 94, suffix: "%", trend: "+6%", icon: "heart.text.square.fill", color: .teal)
            StatCardView(title: "Missed", value: 1, trend: "-2", icon: "exclamationmark.triangle.fill", color: .red, isPositive: false)
        }
        .padding()
    }
}
