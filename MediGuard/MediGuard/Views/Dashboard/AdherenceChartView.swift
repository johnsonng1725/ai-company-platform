import SwiftUI

struct AdherenceChartView: View {
    var values: [Double]
    private let labels = ["M", "T", "W", "T", "F", "S", "S"]
    @State private var appeared = false

    var body: some View {
        HStack(alignment: .bottom, spacing: 12) {
            ForEach(Array(values.enumerated()), id: \.offset) { index, value in
                VStack(spacing: 8) {
                    Text("\(Int(value * 100))%")
                        .font(.medMono)
                        .foregroundStyle(value == 0 ? Color.red : Color.teal)
                        .opacity(appeared ? 1 : 0)

                    GeometryReader { proxy in
                        VStack {
                            Spacer()
                            RoundedRectangle(cornerRadius: 6, style: .continuous)
                                .fill(fill(for: value))
                                .frame(height: max(8, proxy.size.height * CGFloat(appeared ? value : 0)))
                                .shadow(color: index == values.count - 1 ? Color.teal.opacity(0.32) : .clear, radius: 12)
                        }
                    }
                    .frame(height: 128)

                    Text(labels[index % labels.count])
                        .font(.medCaption)
                        .foregroundStyle(index == values.count - 1 ? Color.teal : Color.textMuted)
                }
                .animation(.spring(response: 0.72, dampingFraction: 0.82).delay(Double(index) * 0.08), value: appeared)
            }
        }
        .frame(height: 174)
        .premiumCard()
        .onAppear { appeared = true }
    }

    private func fill(for value: Double) -> LinearGradient {
        if value >= 0.9 {
            return LinearGradient(colors: [Color.teal, Color.teal.opacity(0.6)], startPoint: .top, endPoint: .bottom)
        } else if value > 0 {
            return LinearGradient(colors: [Color.amber, Color.amber.opacity(0.55)], startPoint: .top, endPoint: .bottom)
        } else {
            return LinearGradient(colors: [Color.red.opacity(0.5), Color.red.opacity(0.2)], startPoint: .top, endPoint: .bottom)
        }
    }
}

#Preview {
    ZStack {
        PremiumBackground()
        AdherenceChartView(values: [1, 0.92, 0.72, 1, 0.88, 0.0, 0.96])
            .padding()
    }
}
