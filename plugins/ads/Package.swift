// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "ArrowsAds",
    platforms: [.iOS(.v15)],
    products: [.library(name: "ArrowsAds", targets: ["ArrowsAds"])],
    dependencies: [
        .package(url: "https://github.com/ionic-team/capacitor-swift-pm.git", from: "8.0.0"),
        .package(url: "https://github.com/ironsource-mobile/LevelPlay-Swift-Package", exact: "9.8.0"),
        .package(url: "https://github.com/ironsource-mobile/LevelPlay-UnityAds-Adapter-Swift-Package", exact: "5.14.0")
    ],
    targets: [
        .target(
            name: "ArrowsAds",
            dependencies: [
                .product(name: "Capacitor", package: "capacitor-swift-pm"),
                .product(name: "Cordova", package: "capacitor-swift-pm"),
                .product(name: "UnityMediationSDK", package: "LevelPlay-Swift-Package"),
                .product(name: "UnityAdsAdapter", package: "LevelPlay-UnityAds-Adapter-Swift-Package")
            ],
            path: "ios/Sources/ArrowsAds")
    ]
)
