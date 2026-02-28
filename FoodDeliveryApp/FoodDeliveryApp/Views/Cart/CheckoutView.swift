import SwiftUI

struct CheckoutView: View {
    @EnvironmentObject private var appState: AppState
    @Environment(\.dismiss) private var dismiss

    @State private var address = "221B Baker Street"
    @State private var paymentMethod = "Apple Pay"
    @State private var isPlacingOrder = false
    @State private var orderPlaced = false

    var body: some View {
        NavigationStack {
            Form {
                Section("Delivery Address") {
                    TextField("Address", text: $address)
                }

                Section("Payment") {
                    Picker("Method", selection: $paymentMethod) {
                        Text("Apple Pay").tag("Apple Pay")
                        Text("Credit Card").tag("Credit Card")
                        Text("Cash").tag("Cash")
                    }
                }

                Section("Summary") {
                    HStack {
                        Text("Items")
                        Spacer()
                        Text("$\(appState.cartTotal, specifier: "%.2f")")
                    }
                    HStack {
                        Text("Service Fee")
                        Spacer()
                        Text("$1.99")
                    }
                    HStack {
                        Text("Grand Total")
                        Spacer()
                        Text("$\(appState.cartTotal + 1.99, specifier: "%.2f")")
                            .fontWeight(.bold)
                    }
                }

                Section {
                    Button {
                        placeOrder()
                    } label: {
                        if isPlacingOrder {
                            ProgressView()
                                .frame(maxWidth: .infinity)
                        } else {
                            Text("Place Order")
                                .frame(maxWidth: .infinity)
                        }
                    }
                    .disabled(isPlacingOrder || appState.cartItems.isEmpty)
                }
            }
            .navigationTitle("Checkout")
            .alert("Order Confirmed", isPresented: $orderPlaced) {
                Button("Done") {
                    dismiss()
                }
            } message: {
                Text("Your food is on the way.")
            }
        }
    }

    private func placeOrder() {
        isPlacingOrder = true
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.2) {
            isPlacingOrder = false
            appState.clearCart()
            orderPlaced = true
        }
    }
}
