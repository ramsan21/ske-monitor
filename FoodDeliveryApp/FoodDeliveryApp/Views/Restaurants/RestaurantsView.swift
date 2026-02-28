import SwiftUI

struct RestaurantsView: View {
    @EnvironmentObject private var appState: AppState

    var body: some View {
        NavigationStack {
            List(appState.restaurants) { restaurant in
                NavigationLink {
                    RestaurantDetailView(restaurant: restaurant)
                } label: {
                    VStack(alignment: .leading, spacing: 6) {
                        Text(restaurant.name)
                            .font(.headline)

                        Text("\(restaurant.cuisine) • ⭐️ \(restaurant.rating, specifier: "%.1f")")
                            .font(.subheadline)
                            .foregroundStyle(.secondary)

                        Text("\(restaurant.deliveryTime) • $\(restaurant.deliveryFee, specifier: "%.2f") delivery")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                    .padding(.vertical, 6)
                }
            }
            .navigationTitle("Restaurants")
        }
    }
}
