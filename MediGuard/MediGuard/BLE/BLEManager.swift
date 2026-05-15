import CoreBluetooth
import Foundation
import UIKit
import UserNotifications

final class BLEManager: NSObject, ObservableObject {
    static let serviceUUID = CBUUID(string: "4fafc201-1fb5-459e-8fcc-c5c9c331914b")
    static let characteristicUUID = CBUUID(string: "beb5483e-36e1-4688-b7f5-ea07361b26a8")

    @Published private(set) var connectionState: BLEState = .disconnected
    @Published private(set) var statusMessage = "Disconnected"
    @Published var lastEvent: MedicationEvent?

    var isConnected: Bool { connectionState == .connected }
    var isScanning: Bool { connectionState == .scanning }

    private var centralManager: CBCentralManager!
    private var peripheral: CBPeripheral?
    private var medicationCharacteristic: CBCharacteristic?
    private var reconnectWorkItem: DispatchWorkItem?

    override init() {
        super.init()
        centralManager = CBCentralManager(delegate: self, queue: .main)
    }

    func requestNotificationPermission() {
        UNUserNotificationCenter.current().requestAuthorization(options: [.alert, .badge, .sound]) { _, _ in }
    }

    func startScanning() {
        guard centralManager.state == .poweredOn else {
            statusMessage = "Bluetooth unavailable"
            return
        }

        connectionState = .scanning
        statusMessage = "Scanning for MediGuard"
        centralManager.scanForPeripherals(withServices: [Self.serviceUUID], options: [CBCentralManagerScanOptionAllowDuplicatesKey: false])
    }

    func disconnect() {
        guard let peripheral else { return }
        centralManager.cancelPeripheralConnection(peripheral)
    }

    private func connect(_ peripheral: CBPeripheral) {
        self.peripheral = peripheral
        peripheral.delegate = self
        statusMessage = "Connecting"
        centralManager.stopScan()
        connectionState = .connecting
        centralManager.connect(peripheral)
    }

    private func scheduleReconnect() {
        reconnectWorkItem?.cancel()
        let workItem = DispatchWorkItem { [weak self] in
            self?.startScanning()
        }
        reconnectWorkItem = workItem
        DispatchQueue.main.asyncAfter(deadline: .now() + 3, execute: workItem)
    }

    private func handleNotificationData(_ data: Data) {
        do {
            let payload = try JSONDecoder().decode(BLEMedicationPayload.self, from: data)
            let event = MedicationEvent(
                compartmentId: payload.compartmentId,
                day: payload.day,
                eventType: payload.eventType,
                confidenceScore: payload.confidenceScore,
                timestamp: Date()
            )
            UIImpactFeedbackGenerator(style: .medium).impactOccurred()
            lastEvent = event
        } catch {
            statusMessage = "Received unreadable BLE payload"
        }
    }
}

extension BLEManager: CBCentralManagerDelegate {
    func centralManagerDidUpdateState(_ central: CBCentralManager) {
        switch central.state {
        case .poweredOn:
            startScanning()
        case .poweredOff:
            connectionState = .disconnected
            statusMessage = "Bluetooth is off"
        case .unauthorized:
            statusMessage = "Bluetooth permission needed"
        default:
            statusMessage = "Bluetooth unavailable"
        }
    }

    func centralManager(
        _ central: CBCentralManager,
        didDiscover peripheral: CBPeripheral,
        advertisementData: [String: Any],
        rssi RSSI: NSNumber
    ) {
        let advertisedName = advertisementData[CBAdvertisementDataLocalNameKey] as? String
        guard peripheral.name == "MediGuard" || advertisedName == "MediGuard" else { return }
        connect(peripheral)
    }

    func centralManager(_ central: CBCentralManager, didConnect peripheral: CBPeripheral) {
        connectionState = .connected
        statusMessage = "Connected"
        peripheral.discoverServices([Self.serviceUUID])
    }

    func centralManager(_ central: CBCentralManager, didFailToConnect peripheral: CBPeripheral, error: Error?) {
        connectionState = .disconnected
        statusMessage = "Connection failed"
        scheduleReconnect()
    }

    func centralManager(_ central: CBCentralManager, didDisconnectPeripheral peripheral: CBPeripheral, error: Error?) {
        connectionState = .disconnected
        medicationCharacteristic = nil
        statusMessage = "Disconnected. Reconnecting"
        scheduleReconnect()
    }
}

extension BLEManager: CBPeripheralDelegate {
    func peripheral(_ peripheral: CBPeripheral, didDiscoverServices error: Error?) {
        guard let services = peripheral.services else { return }
        services
            .filter { $0.uuid == Self.serviceUUID }
            .forEach { peripheral.discoverCharacteristics([Self.characteristicUUID], for: $0) }
    }

    func peripheral(_ peripheral: CBPeripheral, didDiscoverCharacteristicsFor service: CBService, error: Error?) {
        guard let characteristic = service.characteristics?.first(where: { $0.uuid == Self.characteristicUUID }) else { return }
        medicationCharacteristic = characteristic
        peripheral.setNotifyValue(true, for: characteristic)
        statusMessage = "Live"
    }

    func peripheral(_ peripheral: CBPeripheral, didUpdateValueFor characteristic: CBCharacteristic, error: Error?) {
        guard characteristic.uuid == Self.characteristicUUID, let data = characteristic.value else { return }
        handleNotificationData(data)
    }
}
