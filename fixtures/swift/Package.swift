// swift-tools-version:6.0
import PackageDescription

let package = Package(
    name: "Cart",
    platforms: [.macOS(.v13)],
    products: [
        .library(name: "Cart", targets: ["Cart"]),
    ],
    targets: [
        .target(name: "Cart"),
        .testTarget(name: "CartTests", dependencies: ["Cart"]),
    ]
)
