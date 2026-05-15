import CryptoKit
import Foundation
import SwiftData

@Model
final class UserProfile {
    var name: String
    var email: String
    var passwordHash: String
    var patientName: String
    var createdAt: Date

    init(name: String, email: String, passwordHash: String, patientName: String) {
        self.name = name
        self.email = email
        self.passwordHash = passwordHash
        self.patientName = patientName
        self.createdAt = Date()
    }
}

@Model
final class Medication {
    var compartmentId: Int
    var name: String
    var dosage: String
    var scheduledTime: String
    var dayOfWeek: String

    init(compartmentId: Int, name: String, dosage: String, scheduledTime: String, dayOfWeek: String) {
        self.compartmentId = compartmentId
        self.name = name
        self.dosage = dosage
        self.scheduledTime = scheduledTime
        self.dayOfWeek = dayOfWeek
    }
}

extension String {
    var sha256Hash: String {
        let data = Data(utf8)
        let hash = SHA256.hash(data: data)
        return hash.compactMap { String(format: "%02x", $0) }.joined()
    }

    var isBlank: Bool { trimmingCharacters(in: .whitespaces).isEmpty }
}

extension Date {
    var weekdayAbbreviation: String {
        let f = DateFormatter()
        f.locale = Locale(identifier: "en_US")
        f.dateFormat = "EEE"
        return f.string(from: self).uppercased()
    }
}
