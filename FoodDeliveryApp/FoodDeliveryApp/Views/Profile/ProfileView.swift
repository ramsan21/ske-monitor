import SwiftUI

struct ProfileView: View {
    var body: some View {
        NavigationStack {
            Form {
                Section {
                    HStack(spacing: 12) {
                        Image(systemName: "person.crop.circle.fill")
                            .font(.system(size: 44))
                            .foregroundStyle(.orange)

                        VStack(alignment: .leading) {
                            Text("Alex Johnson")
                                .font(.headline)
                            Text("alex@email.com")
                                .font(.subheadline)
                                .foregroundStyle(.secondary)
                        }
                    }
                    .padding(.vertical, 4)
                }

                Section("Account") {
                    Label("Saved Addresses", systemImage: "mappin.and.ellipse")
                    Label("Payment Methods", systemImage: "creditcard")
                    Label("Order History", systemImage: "clock.arrow.circlepath")
                }

                Section("Support") {
                    Label("Help Center", systemImage: "questionmark.circle")
                    Label("Contact Us", systemImage: "phone")
                }
            }
            .navigationTitle("Profile")
        }
    }
}
