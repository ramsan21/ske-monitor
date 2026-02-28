import Foundation

struct CartItem: Identifiable {
    let id = UUID()
    let restaurantName: String
    let menuItem: MenuItem
    var quantity: Int

    var subtotal: Double {
        Double(quantity) * menuItem.price
    }
}
