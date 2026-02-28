import Foundation

struct Restaurant: Identifiable, Hashable {
    let id = UUID()
    let name: String
    let cuisine: String
    let rating: Double
    let deliveryTime: String
    let deliveryFee: Double
    let imageName: String
    let menu: [MenuItem]
}
