import Foundation
import Capacitor
import StoreKit

/// Socket packs, through Apple's own StoreKit 2. Apple shows the payment sheet and takes the money.
/// A purchase stays "waiting" until the game has saved the sockets and calls done(), so one that is interrupted
/// (app closed, no signal, Ask to Buy) is handed over again the next time the app starts.
@objc(ArrowsShopPlugin)
public class ArrowsShopPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "ArrowsShopPlugin"
    public let jsName = "ArrowsShop"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "products", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "buy", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "waiting", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "done", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "restore", returnType: CAPPluginReturnPromise)
    ]
    private var updates: Task<Void, Never>?

    override public func load() {
        // purchases that finish outside the payment sheet: Ask to Buy approved later, or another device
        updates = Task { [weak self] in
            for await result in Transaction.updates {
                guard case .verified(let t) = result, t.revocationDate == nil else { continue }
                self?.notifyListeners("bought", data: Self.info(t), retainUntilConsumed: true)
            }
        }
    }

    deinit { updates?.cancel() }

    private static func info(_ t: Transaction) -> [String: Any] {
        ["id": t.productID, "key": String(t.originalID), "tx": String(t.id)]
    }

    /// { ids } -> { products: [{ id, price }] }, with Apple's price in the player's own currency
    @objc func products(_ call: CAPPluginCall) {
        let ids = (call.getArray("ids") ?? []).compactMap { $0 as? String }
        guard AppStore.canMakePayments else { return call.resolve(["products": [[String: Any]](), "off": true]) }
        Task {
            do {
                let found = try await Product.products(for: ids)
                call.resolve(["products": found.map { ["id": $0.id, "price": $0.displayPrice] }])
            } catch { call.reject(error.localizedDescription) }
        }
    }

    /// { id } -> { result: bought | pending | cancelled | unverified, id, key, tx }
    @objc func buy(_ call: CAPPluginCall) {
        guard let id = call.getString("id") else { return call.reject("id is needed") }
        Task { @MainActor in
            do {
                guard let product = try await Product.products(for: [id]).first else { return call.reject("not for sale") }
                switch try await product.purchase() {
                case .success(.verified(let t)):
                    var out = Self.info(t)
                    out["result"] = "bought"
                    call.resolve(out)
                case .success(.unverified): call.resolve(["result": "unverified"])
                case .pending: call.resolve(["result": "pending"])
                case .userCancelled: call.resolve(["result": "cancelled"])
                @unknown default: call.resolve(["result": "cancelled"])
                }
            } catch { call.reject(error.localizedDescription) }
        }
    }

    /// paid for, but the game has not said done() yet -> { list: [{ id, key, tx }] }
    @objc func waiting(_ call: CAPPluginCall) {
        Task {
            var list: [[String: Any]] = []
            for await result in Transaction.unfinished {
                if case .verified(let t) = result, t.revocationDate == nil { list.append(Self.info(t)) }
            }
            call.resolve(["list": list])
        }
    }

    /// { tx }: the game has saved what was bought
    @objc func done(_ call: CAPPluginCall) {
        let tx = call.getString("tx") ?? ""
        Task {
            for await result in Transaction.unfinished {
                if case .verified(let t) = result, String(t.id) == tx { await t.finish() }
            }
            call.resolve([:])
        }
    }

    /// one-time packs this Apple account already owns -> { list: [{ id, key, tx }] }
    @objc func restore(_ call: CAPPluginCall) {
        Task {
            do { try await AppStore.sync() } catch { return call.reject(error.localizedDescription) }
            var list: [[String: Any]] = []
            for await result in Transaction.currentEntitlements {
                if case .verified(let t) = result, t.revocationDate == nil { list.append(Self.info(t)) }
            }
            call.resolve(["list": list])
        }
    }
}
