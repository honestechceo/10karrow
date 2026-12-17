import Foundation
import Capacitor
import IronSource

/// One rewarded video at a time, through Unity LevelPlay. app/ads.js is the other half.
/// The game never asks for permission to track, so the SDK is told not to use personal data for ads.
@objc(ArrowsAdsPlugin)
public class ArrowsAdsPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "ArrowsAdsPlugin"
    public let jsName = "ArrowsAds"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "start", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "load", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "show", returnType: CAPPluginReturnPromise)
    ]
    private var ad: LPMRewardedAd?
    private var started = false
    private var showing: CAPPluginCall?
    private var earned = false

    private var testFlight: Bool { Bundle.main.appStoreReceiptURL?.lastPathComponent == "sandboxReceipt" }

    /// { appKey, unit, suite } -> { ok, testFlight, error? }. suite opens Unity's own test screen (TestFlight only).
    @objc func start(_ call: CAPPluginCall) {
        guard let key = call.getString("appKey"), let unit = call.getString("unit") else { return call.reject("appKey and unit are needed") }
        let suite = call.getBool("suite", false) && testFlight
        DispatchQueue.main.async {
            if self.started { return call.resolve(["ok": true, "testFlight": self.testFlight]) }
            LPMPrivacySettings.setGDPRConsent(false)
            LPMPrivacySettings.setCCPA(true)
            if suite { LevelPlay.setMetaDataWithKey("is_test_suite", value: "enable") }
            LevelPlay.initWith(LPMInitRequestBuilder(appKey: key).build()) { _, error in
                DispatchQueue.main.async {
                    if let error = error {
                        return call.resolve(["ok": false, "testFlight": self.testFlight, "error": error.localizedDescription])
                    }
                    self.started = true
                    if suite, let vc = self.bridge?.viewController {
                        LevelPlay.launchTestSuite(vc)
                    } else {
                        let ad = LPMRewardedAd(adUnitId: unit)
                        ad.setDelegate(self)
                        self.ad = ad
                    }
                    call.resolve(["ok": true, "testFlight": self.testFlight])
                }
            }
        }
    }

    @objc func load(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            self.ad?.loadAd()
            call.resolve()
        }
    }

    /// -> { result }: "earned" (watched), "closed" (left early) or "none" (there was nothing to show)
    @objc func show(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            guard self.showing == nil, let ad = self.ad, ad.isAdReady(), let vc = self.bridge?.viewController else {
                return call.resolve(["result": "none"])
            }
            self.earned = false
            self.showing = call
            ad.showAd(viewController: vc, placementName: nil)
        }
    }

    private func finish(_ result: String) {
        showing?.resolve(["result": result])
        showing = nil
    }
    private func tell(_ ready: Bool, _ error: String = "") {
        notifyListeners("ad", data: ["ready": ready, "error": error])
    }
}

extension ArrowsAdsPlugin: LPMRewardedAdDelegate {
    public func didLoadAd(with adInfo: LPMAdInfo) { tell(true) }
    public func didFailToLoadAd(withAdUnitId adUnitId: String, error: Error) { tell(false, error.localizedDescription) }
    public func didChangeAdInfo(_ adInfo: LPMAdInfo) {}
    public func didDisplayAd(with adInfo: LPMAdInfo) {}
    public func didFailToDisplayAd(with adInfo: LPMAdInfo, error: Error) {
        finish("none")
        tell(false, error.localizedDescription)
    }
    public func didClickAd(with adInfo: LPMAdInfo) {}
    public func didRewardAd(with adInfo: LPMAdInfo, reward: LPMReward) {
        earned = true
    }
    public func didCloseAd(with adInfo: LPMAdInfo) {
        // the reward can arrive just after the video closes
        DispatchQueue.main.asyncAfter(deadline: .now() + 1) {
            self.finish(self.earned ? "earned" : "closed")
            self.tell(false)
        }
    }
}
