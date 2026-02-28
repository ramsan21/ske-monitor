import SwiftUI

struct RestaurantDetailView: View {
    @EnvironmentObject private var appState: AppState
    let restaurant: Restaurant

    var body: some View {
        List {
            Section {
                VStack(alignment: .leading, spacing: 8) {
                    Text(restaurant.name)
                        .font(.title2.bold())

                    Text("\(restaurant.cuisine) • ⭐️ \(restaurant.rating, specifier: "%.1f")")
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                }
                .padding(.vertical, 6)
            }

            Section("Menu") {
                ForEach(restaurant.menu) { item in
                    HStack {
                        VStack(alignment: .leading, spacing: 4) {
                            Text(item.name)
                                .font(.headline)

                            Text(item.description)
                                .font(.caption)
                                .foregroundStyle(.secondary)

                            Text("$\(item.price, specifier: "%.2f")")
                                .font(.subheadline.weight(.semibold))
                        }

                        Spacer()

                        Button("Add") {
                            appState.addToCart(restaurant: restaurant, item: item)
                        }
                        .buttonStyle(.borderedProminent)
                    }
                    .padding(.vertical, 4)
                }
            }
        }
        .navigationTitle("Details")
        .navigationBarTitleDisplayMode(.inline)
    }
}
