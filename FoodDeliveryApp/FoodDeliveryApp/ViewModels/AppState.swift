import Foundation

final class AppState: ObservableObject {
    @Published var restaurants: [Restaurant] = SampleData.restaurants
    @Published var cartItems: [CartItem] = []

    var cartTotal: Double {
        cartItems.reduce(0) { $0 + $1.subtotal }
    }

    func addToCart(restaurant: Restaurant, item: MenuItem) {
        if let index = cartItems.firstIndex(where: { $0.menuItem == item && $0.restaurantName == restaurant.name }) {
            cartItems[index].quantity += 1
        } else {
            cartItems.append(CartItem(restaurantName: restaurant.name, menuItem: item, quantity: 1))
        }
    }

    func updateQuantity(for cartItem: CartItem, quantity: Int) {
        guard let index = cartItems.firstIndex(where: { $0.id == cartItem.id }) else { return }
        if quantity <= 0 {
            cartItems.remove(at: index)
        } else {
            cartItems[index].quantity = quantity
        }
    }

    func clearCart() {
        cartItems.removeAll()
    }
}
