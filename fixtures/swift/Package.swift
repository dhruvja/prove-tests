// swift-tools-version:6.0
import PackageDescription

let package = Package(
    name: "Cart",
    platforms: [.macOS(.v13)],
    products: [
        .library(name: "Cart", targets: ["Cart"]),
    ],
    dependencies: [
        .package(path: "Packages/Currency"),
    ],
    targets: [
        .target(name: "Cart", dependencies: [
            .product(name: "Currency", package: "Currency"),
        ]),
        .testTarget(name: "CartTests", dependencies: ["Cart"]),
    ]
)
