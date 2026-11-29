// swift-tools-version:6.0
import PackageDescription

let package = Package(
    name: "Currency",
    products: [
        .library(name: "Currency", targets: ["Currency"]),
    ],
    targets: [
        .target(name: "Currency"),
    ]
)
