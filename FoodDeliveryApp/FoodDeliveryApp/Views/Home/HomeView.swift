import SwiftUI

struct HomeView: View {
    @EnvironmentObject private var appState: AppState

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    Text("Delivering to")
                        .font(.subheadline)
                        .foregroundStyle(.secondary)

                    Text("221B Baker Street")
                        .font(.title2.bold())

                    Text("Popular near you")
                        .font(.headline)
                        .padding(.top, 4)

                    ForEach(appState.restaurants.prefix(2)) { restaurant in
                        NavigationLink {
                            RestaurantDetailView(restaurant: restaurant)
                        } label: {
                            RestaurantCardView(restaurant: restaurant)
                        }
                        .buttonStyle(.plain)
                    }
                }
                .padding()
            }
            .navigationTitle("Food Delivery")
        }
    }
}

private struct RestaurantCardView: View {
    let restaurant: Restaurant

    var body: some View {
        HStack(spacing: 12) {
            Image(systemName: restaurant.imageName)
                .font(.title)
                .frame(width: 56, height: 56)
                .background(Color.orange.opacity(0.15))
                .clipShape(RoundedRectangle(cornerRadius: 12))

            VStack(alignment: .leading, spacing: 4) {
                Text(restaurant.name)
                    .font(.headline)
                    .foregroundStyle(.primary)

                Text("\(restaurant.cuisine) • ⭐️ \(restaurant.rating, specifier: "%.1f")")
                    .font(.subheadline)
                    .foregroundStyle(.secondary)

                Text("\(restaurant.deliveryTime) • $\(restaurant.deliveryFee, specifier: "%.2f") delivery")
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }

            Spacer()
        }
        .padding()
        .background(Color(.secondarySystemBackground))
        .clipShape(RoundedRectangle(cornerRadius: 14))
    }
}
