# FitCheck

**Your wardrobe. Your wishlist. Your perfect look — powered by AI.**

FitCheck is an AI-powered virtual wardrobe and fashion assistance application designed to help users organize their clothing, discover outfit combinations, save favourite looks, and make smarter online shopping decisions.

The project combines **Computer Vision, AI-based garment detection, outfit recommendation, wardrobe management, and cross-platform fashion wishlist management** in a single application.

---

## About the Project

Online shoppers and fashion users often face three common problems:

- Clothing items are scattered across physical wardrobes and different shopping platforms.
- Creating suitable outfit combinations can be difficult.
- It is difficult to visualize whether a new item will work well with clothes already owned.

FitCheck aims to bring these activities together into one intelligent digital wardrobe.

The application allows users to upload clothing or outfit photographs, detect garments using AI, organize their wardrobe, generate outfit recommendations, save favourite items and outfits, and maintain products from different ecommerce platforms in a centralized wishlist.

---

## Features

### AI-Powered Digital Wardrobe

Users can upload individual garment images or outfit photographs to their digital wardrobe.

FitCheck uses a fashion-specific object detection model to identify clothing items from uploaded photographs.

The current detection pipeline can recognize garment categories such as:

- Tops
- Trousers
- Skirts
- Dresses
- Jackets / outerwear
- Shorts
- Vests

When multiple garments are detected, FitCheck separates them into individual items and allows the user to review the results before adding them to the wardrobe.

Users can:

- Review detected garments
- Edit garment names
- Correct categories
- Select colors
- Select occasions
- Remove unwanted detections
- Add multiple detected garments at once

---

### Garment Image Processing

Detected garments are processed into a standardized format before being stored.

FitCheck currently performs:

- Garment detection
- Garment cropping
- Background removal
- Aspect-ratio-preserving resizing
- Image centering
- Standardized garment presentation

The processed images are used throughout the wardrobe and outfit recommendation interface.

---

### Smart Processing and Caching

AI operations can be computationally expensive.

FitCheck uses file hashing and Streamlit session state to ensure an uploaded image is analyzed only when necessary.

Changing fields such as:

- Name
- Color
- Occasion
- Category

does not cause the AI models to repeatedly process the same image.

This significantly improves application responsiveness.

---

### My Wardrobe

The wardrobe provides a visual gallery of the user's clothing collection.

Garment cards use a clean fashion-oriented interface with hover-based information.

Each item stores:

- Name
- Category
- Color
- Occasion
- Processed garment image

Users can also delete clothing items from their wardrobe.

---

### Favourites

Users can mark wardrobe items as favourites.

Favourite items are displayed separately on the **Favourites** page while continuing to reference the original wardrobe item rather than creating duplicate data.

---

### AI Outfit Generator

FitCheck generates outfit combinations using clothing already available in the user's wardrobe.
