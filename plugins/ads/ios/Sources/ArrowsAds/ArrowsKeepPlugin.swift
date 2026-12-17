import Foundation
import Capacitor
import Security

/// A second copy of the player's progress in the iPhone's keychain, which iOS leaves alone when an app is deleted.
/// Nothing leaves the phone. web/index.html decides when to write it, and reads it only when a new install has no progress.
@objc(ArrowsKeepPlugin)
public class ArrowsKeepPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "ArrowsKeepPlugin"
    public let jsName = "ArrowsKeep"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "write", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "read", returnType: CAPPluginReturnPromise)
    ]
    private let item: [String: Any] = [
        kSecClass as String: kSecClassGenericPassword,
        kSecAttrService as String: "com.honestech.tenthousandarrows.progress",
        kSecAttrAccount as String: "progress"
    ]
    private let queue = DispatchQueue(label: "arrows.keep")

    @objc func write(_ call: CAPPluginCall) {
        guard let data = call.getString("data")?.data(using: .utf8) else { return call.reject("data is needed") }
        queue.async {
            var status = SecItemUpdate(self.item as CFDictionary, [kSecValueData as String: data] as CFDictionary)
            if status == errSecItemNotFound {
                var add = self.item
                add[kSecValueData as String] = data
                add[kSecAttrAccessible as String] = kSecAttrAccessibleAfterFirstUnlock
                status = SecItemAdd(add as CFDictionary, nil)
            }
            if status == errSecSuccess { call.resolve() } else { call.reject("keychain \(status)") }
        }
    }

    /// -> { data }, or {} when nothing was ever kept. An error means "could not look", which is not the same thing.
    @objc func read(_ call: CAPPluginCall) {
        queue.async {
            var query = self.item
            query[kSecReturnData as String] = true
            var out: CFTypeRef?
            let status = SecItemCopyMatching(query as CFDictionary, &out)
            if status == errSecItemNotFound { return call.resolve([:]) }
            guard status == errSecSuccess, let data = out as? Data, let text = String(data: data, encoding: .utf8) else {
                return call.reject("keychain \(status)")
            }
            call.resolve(["data": text])
        }
    }
}
