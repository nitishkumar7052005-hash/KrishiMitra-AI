
# KrishiMitra AI - Disease Treatment Recommendations

DISEASE_RECOMMENDATIONS = {

    "Tomato_healthy": {
        "status": "Healthy",
        "treatment": [
            "No disease treatment is required.",
            "Continue regular crop monitoring."
        ],
        "organic": [
            "Use compost to maintain soil health.",
            "Apply neem-based products only when needed."
        ],
        "prevention": [
            "Provide proper sunlight and watering.",
            "Avoid excess moisture on leaves.",
            "Inspect plants regularly."
        ]
    },

    "Tomato_Early_blight": {
        "status": "Disease Detected",
        "treatment": [
            "Remove and safely dispose of infected leaves.",
            "Improve air circulation between plants.",
            "Use a locally approved fungicide if required."
        ],
        "organic": [
            "Use compost and maintain healthy soil.",
            "Neem-based products may help with general pest management."
        ],
        "prevention": [
            "Avoid overhead watering.",
            "Rotate crops.",
            "Remove infected plant debris."
        ]
    },

    "Tomato_Late_blight": {
        "status": "Disease Detected",
        "treatment": [
            "Remove severely infected plant parts.",
            "Avoid moving through wet crops.",
            "Seek local agricultural advice for suitable fungicide treatment."
        ],
        "organic": [
            "Remove infected leaves and plant debris.",
            "Maintain good field sanitation."
        ],
        "prevention": [
            "Avoid prolonged leaf wetness.",
            "Provide proper plant spacing.",
            "Monitor crops during cool and humid weather."
        ]
    },

    "Tomato_Bacterial_spot": {
        "status": "Disease Detected",
        "treatment": [
            "Remove badly infected leaves.",
            "Avoid handling plants when wet.",
            "Consult an agriculture expert for suitable control measures."
        ],
        "organic": [
            "Maintain field sanitation.",
            "Remove infected plant debris."
        ],
        "prevention": [
            "Use healthy seeds and seedlings.",
            "Avoid overhead irrigation.",
            "Rotate crops."
        ]
    },

    "Tomato_Leaf_Mold": {
        "status": "Disease Detected",
        "treatment": [
            "Remove infected leaves carefully.",
            "Improve ventilation around plants.",
            "Use an approved fungicide if recommended locally."
        ],
        "organic": [
            "Remove infected plant material.",
            "Maintain good air circulation."
        ],
        "prevention": [
            "Avoid excess humidity.",
            "Provide proper spacing.",
            "Water near the soil."
        ]
    },

    "Tomato_Septoria_leaf_spot": {
        "status": "Disease Detected",
        "treatment": [
            "Remove infected lower leaves.",
            "Keep leaves away from soil contact.",
            "Use locally recommended fungicide if necessary."
        ],
        "organic": [
            "Remove infected leaves and debris.",
            "Use organic mulch to reduce soil splash."
        ],
        "prevention": [
            "Rotate crops.",
            "Avoid overhead watering.",
            "Maintain proper plant spacing."
        ]
    },

    "Tomato_Spider_mites_Two_spotted_spider_mite": {
        "status": "Pest Detected",
        "treatment": [
            "Inspect the underside of leaves.",
            "Remove heavily infested leaves.",
            "Use a locally approved mite-control product if needed."
        ],
        "organic": [
            "Neem-based products may help when used according to the label.",
            "Encourage beneficial predatory insects."
        ],
        "prevention": [
            "Monitor leaves regularly.",
            "Avoid excessive dust around plants.",
            "Maintain proper crop care."
        ]
    },

    "Tomato__Target_Spot": {
        "status": "Disease Detected",
        "treatment": [
            "Remove severely infected leaves.",
            "Improve air circulation.",
            "Seek local advice about suitable fungicide use."
        ],
        "organic": [
            "Remove infected plant debris.",
            "Maintain field hygiene."
        ],
        "prevention": [
            "Avoid overhead irrigation.",
            "Rotate crops.",
            "Maintain proper spacing."
        ]
    },

    "Tomato__Tomato_mosaic_virus": {
        "status": "Viral Disease Detected",
        "treatment": [
            "There is no direct cure for infected plants.",
            "Remove severely infected plants carefully.",
            "Disinfect tools after handling infected plants."
        ],
        "organic": [
            "Remove infected plant material.",
            "Maintain clean tools and healthy seedlings."
        ],
        "prevention": [
            "Use certified healthy seeds.",
            "Control weeds around the field.",
            "Wash hands before handling plants."
        ]
    },
"Tomato__Tomato_YellowLeaf__Curl_Virus": {
        "status": "Viral Disease Detected",
        "treatment": [
            "Remove severely infected plants where appropriate.",
            "Monitor whitefly populations.",
            "Seek local agricultural guidance."
        ],
        "organic": [
            "Use yellow sticky traps to monitor whiteflies.",
            "Remove weeds that may host whiteflies."
        ],
        "prevention": [
            "Use healthy seedlings.",
            "Monitor whiteflies regularly.",
            "Keep the field free from weeds."
        ]
    },

    "Potato___healthy": {
        "status": "Healthy",
        "treatment": [
            "No disease treatment is required.",
            "Continue regular crop monitoring."
        ],
        "organic": [
            "Use well-decomposed compost.",
            "Maintain healthy soil."
        ],
        "prevention": [
            "Use healthy seed potatoes.",
            "Avoid waterlogging.",
            "Monitor plants regularly."
        ]
    },

    "Potato___Early_blight": {
        "status": "Disease Detected",
        "treatment": [
            "Remove infected leaves.",
            "Maintain proper plant spacing.",
            "Use locally approved fungicide if necessary."
        ],
        "organic": [
            "Remove infected plant debris.",
            "Maintain soil health with compost."
        ],
        "prevention": [
            "Rotate crops.",
            "Avoid overhead watering.",
            "Use healthy seed potatoes."
        ]
    },

    "Potato___Late_blight": {
        "status": "Disease Detected",
        "treatment": [
            "Remove infected plant material safely.",
            "Seek urgent local agricultural advice.",
            "Use approved disease-control products only as directed."
        ],
        "organic": [
            "Remove infected debris.",
            "Maintain field sanitation."
        ],
        "prevention": [
            "Use healthy seed potatoes.",
            "Avoid prolonged leaf wetness.",
            "Monitor crops during cool, humid weather."
        ]
    },

    "Pepper__bell___healthy": {
        "status": "Healthy",
        "treatment": [
            "No disease treatment is required.",
            "Continue regular crop monitoring."
        ],
        "organic": [
            "Use compost to maintain soil fertility.",
            "Maintain proper irrigation."
        ],
        "prevention": [
            "Use healthy seedlings.",
            "Avoid waterlogging.",
            "Inspect leaves regularly."
        ]
    },

    "Pepper__bell___Bacterial_spot": {
        "status": "Disease Detected",
        "treatment": [
            "Remove severely infected leaves.",
            "Avoid handling wet plants.",
            "Consult a local agriculture expert."
        ],
        "organic": [
            "Remove infected plant debris.",
            "Maintain field hygiene."
        ],
        "prevention": [
            "Use disease-free seeds.",
            "Avoid overhead irrigation.",
            "Rotate crops."
        ]
    }
}


def get_recommendations(disease_name):

    result = DISEASE_RECOMMENDATIONS.get(disease_name)

    if result:
        return result

    return {
        "status": "Information Unavailable",
        "treatment": ["Please consult a local agriculture expert."],
        "organic": ["Maintain proper crop hygiene."],
        "prevention": ["Monitor your crop regularly."]
    }
