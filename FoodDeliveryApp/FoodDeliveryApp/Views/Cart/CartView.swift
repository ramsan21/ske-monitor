import SwiftUI

struct CartView: View {
    @EnvironmentObject private var appState: AppState
    @State private var showCheckout = false

    var body: some View {
        NavigationStack {
            VStack {
                if appState.cartItems.isEmpty {
                    ContentUnavailableView("Your cart is empty", systemImage: "cart")
                } else {
                    List {
                        ForEach(appState.cartItems) { cartItem in
                            HStack {
                                VStack(alignment: .leading, spacing: 4) {
                                    Text(cartItem.menuItem.name)
                                        .font(.headline)

                                    Text(cartItem.restaurantName)
                                        .font(.caption)
                                        .foregroundStyle(.secondary)

                                    Text("$\(cartItem.subtotal, specifier: "%.2f")")
                                        .font(.subheadline.weight(.semibold))
                                }

                                Spacer()

                                Stepper(value: Binding(
                                    get: { cartItem.quantity },
                                    set: { appState.updateQuantity(for: cartItem, quantity: $0) }
                                ), in: 0...20) {
                                    Text("\(cartItem.quantity)")
                                }
                                .frame(width: 110)
                            }
                            .padding(.vertical, 4)
                        }
                    }

                    VStack(spacing: 12) {
                        HStack {
                            Text("Total")
                                .font(.headline)
                            Spacer()
                            Text("$\(appState.cartTotal, specifier: "%.2f")")
                                .font(.headline)
                        }

                        Button("Proceed to Checkout") {
                            showCheckout = true
                        }
                        .buttonStyle(.borderedProminent)
                        .frame(maxWidth: .infinity)
                    }
                    .padding()
                }
            }
            .navigationTitle("Cart")
            .sheet(isPresented: $showCheckout) {
                CheckoutView()
            }
        }
    }
}
