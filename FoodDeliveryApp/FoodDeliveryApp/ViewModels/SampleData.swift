import Foundation

enum SampleData {
    static let restaurants: [Restaurant] = [
        Restaurant(
            name: "Green Bowl",
            cuisine: "Healthy",
            rating: 4.8,
            deliveryTime: "20-30 min",
            deliveryFee: 1.99,
            imageName: "leaf",
            menu: [
                MenuItem(name: "Avocado Salad", description: "Fresh greens, avocado, and seeds", price: 10.99, imageName: "leaf.circle"),
                MenuItem(name: "Protein Bowl", description: "Quinoa, chicken, and roasted veggies", price: 12.99, imageName: "flame")
            ]
        ),
        Restaurant(
            name: "Urban Pizza",
            cuisine: "Italian",
            rating: 4.6,
            deliveryTime: "25-35 min",
            deliveryFee: 2.49,
            imageName: "fork.knife.circle",
            menu: [
                MenuItem(name: "Margherita", description: "Classic tomato, basil, mozzarella", price: 13.50, imageName: "circle.grid.3x3.fill"),
                MenuItem(name: "Pepperoni", description: "Loaded with spicy pepperoni", price: 14.99, imageName: "circle.hexagongrid.fill")
            ]
        ),
        Restaurant(
            name: "Sushi Bay",
            cuisine: "Japanese",
            rating: 4.9,
            deliveryTime: "30-40 min",
            deliveryFee: 3.49,
            imageName: "fish",
            menu: [
                MenuItem(name: "Salmon Roll", description: "Fresh salmon with cucumber", price: 11.99, imageName: "capsule"),
                MenuItem(name: "Dragon Roll", description: "Eel, avocado, and tempura crunch", price: 15.99, imageName: "bolt.horizontal.circle")
            ]
        )
    ]
}
