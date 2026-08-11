// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "swiftui-calculator",
    platforms: [
        .macOS(.v13)
    ],
    products: [
        .executable(
            name: "swiftui-calculator",
            targets: ["swiftui-calculator"]
        )
    ],
    targets: [
        .executableTarget(
            name: "swiftui-calculator",
            path: "Sources"
        )
    ]
)
