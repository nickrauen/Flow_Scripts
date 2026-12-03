# -*- coding: utf-8 -*-
"""
================================================================================
Script:       flow_ai_scale_manager.py
Version:      1.30.0
Last Updated: 2026-11-25
Description:  Scale & People/Vehicle Manager for Flow AI Tools
              Gerenciador de bibliotecas de escala 3D com suporte a figuras
              humanas e veículos low-poly, com traduções em PT, EN e ES.
================================================================================
"""
__version__ = "1.30.0"
SCRIPT_VERSION = "1.30.0"

import os
import re
import unicodedata

try:
    from pymxs import runtime as rt
except ImportError:
    rt = None

# Diretório padrão de assets
ASSETS_DIR = r"C:\Users\Nick\Desktop\TESTE_HUB_AI\Escalas_Humanas\Max_and_Tumbnails"

MODELS_METADATA = [
    {
        "id": "Homem_em_Pe",
        "height": "1.79m",
        "cat": "homem",
        "name_pt": "Homem em Pé",
        "name_en": "Standing Man",
        "name_es": "Hombre de Pie",
        "tag_pt": "Em pé",
        "tag_en": "Standing",
        "tag_es": "De pie",
    },
    {
        "id": "Homem_Andando",
        "height": "1.78m",
        "cat": "homem",
        "name_pt": "Homem Andando",
        "name_en": "Walking Man",
        "name_es": "Hombre Caminando",
        "tag_pt": "Caminhando",
        "tag_en": "Walking",
        "tag_es": "Caminando",
    },
    {
        "id": "Homem_Celular",
        "height": "1.78m",
        "cat": "homem",
        "name_pt": "Homem no Celular",
        "name_en": "Man on Phone",
        "name_es": "Hombre con Móvil",
        "tag_pt": "Celular",
        "tag_en": "Phone",
        "tag_es": "Celular",
    },
    {
        "id": "Homem_Cooper",
        "height": "1.78m",
        "cat": "atividade",
        "name_pt": "Homem Cooper",
        "name_en": "Man Jogging",
        "name_es": "Hombre Trotando",
        "tag_pt": "Esporte",
        "tag_en": "Sport",
        "tag_es": "Deporte",
    },
    {
        "id": "Homem_Correndo",
        "height": "1.75m",
        "cat": "atividade",
        "name_pt": "Homem Correndo",
        "name_en": "Man Running",
        "name_es": "Hombre Corriendo",
        "tag_pt": "Corrida",
        "tag_en": "Running",
        "tag_es": "Carrera",
    },
    {
        "id": "Homem_Guarda_Corpo",
        "height": "1.78m",
        "cat": "homem",
        "name_pt": "Homem Guarda-Corpo",
        "name_en": "Man on Railing",
        "name_es": "Hombre en Barandilla",
        "tag_pt": "Apoiado",
        "tag_en": "Railing",
        "tag_es": "Apoyado",
    },
    {
        "id": "Homem_Patinete",
        "height": "1.82m",
        "cat": "atividade",
        "name_pt": "Homem Patinete",
        "name_en": "Man on Scooter",
        "name_es": "Hombre en Patinete",
        "tag_pt": "Patinete",
        "tag_en": "Scooter",
        "tag_es": "Patinete",
    },
    {
        "id": "Homem_Pet",
        "height": "1.78m",
        "cat": "atividade",
        "name_pt": "Homem com Pet",
        "name_en": "Man with Dog",
        "name_es": "Hombre con Mascota",
        "tag_pt": "Passeio",
        "tag_en": "Pet Walk",
        "tag_es": "Paseo",
    },
    {
        "id": "Homem_Sentado",
        "height": "1.32m",
        "cat": "sentado",
        "name_pt": "Homem Sentado",
        "name_en": "Man Sitting",
        "name_es": "Hombre Sentado",
        "tag_pt": "Sentado",
        "tag_en": "Sitting",
        "tag_es": "Sentado",
    },
    {
        "id": "Homem_Sentado_Laptop",
        "height": "1.30m",
        "cat": "sentado",
        "name_pt": "Homem c/ Laptop",
        "name_en": "Man with Laptop",
        "name_es": "Hombre con Portátil",
        "tag_pt": "Office",
        "tag_en": "Office",
        "tag_es": "Oficina",
    },
    {
        "id": "Mulher_em_Pe",
        "height": "1.68m",
        "cat": "mulher",
        "name_pt": "Mulher em Pé",
        "name_en": "Standing Woman",
        "name_es": "Mujer de Pie",
        "tag_pt": "Em pé",
        "tag_en": "Standing",
        "tag_es": "De pie",
    },
    {
        "id": "Mulher_Andando",
        "height": "1.68m",
        "cat": "mulher",
        "name_pt": "Mulher Andando",
        "name_en": "Walking Woman",
        "name_es": "Mujer Caminando",
        "tag_pt": "Caminhando",
        "tag_en": "Walking",
        "tag_es": "Caminando",
    },
    {
        "id": "Mulher_Correndo",
        "height": "1.66m",
        "cat": "atividade",
        "name_pt": "Mulher Correndo",
        "name_en": "Woman Running",
        "name_es": "Mujer Corriendo",
        "tag_pt": "Corrida",
        "tag_en": "Running",
        "tag_es": "Carrera",
    },
    {
        "id": "Mulher_Espreguicadeira",
        "height": "0.95m",
        "cat": "sentado",
        "name_pt": "Mulher Espreguiçadeira",
        "name_en": "Woman Sunbathing",
        "name_es": "Mujer en Tumbona",
        "tag_pt": "Relax",
        "tag_en": "Relax",
        "tag_es": "Relax",
    },
    {
        "id": "Mulher_Nadando",
        "height": "0.50m",
        "cat": "atividade",
        "name_pt": "Mulher Nadando",
        "name_en": "Woman Swimming",
        "name_es": "Mujer Nadando",
        "tag_pt": "Piscina",
        "tag_en": "Pool",
        "tag_es": "Piscina",
    },
    {
        "id": "Mulher_Sentada",
        "height": "1.25m",
        "cat": "sentado",
        "name_pt": "Mulher Sentada",
        "name_en": "Woman Sitting",
        "name_es": "Mujer Sentada",
        "tag_pt": "Sentada",
        "tag_en": "Sitting",
        "tag_es": "Sentada",
    },
    {
        "id": "Mulher_Sentada_Perna_Cruzada",
        "height": "1.24m",
        "cat": "sentado",
        "name_pt": "Mulher Perna Cruzada",
        "name_en": "Woman Cross-legged",
        "name_es": "Mujer Pierna Cruzada",
        "tag_pt": "Elegante",
        "tag_en": "Elegant",
        "tag_es": "Elegante",
    },
    {
        "id": "Ciclista",
        "height": "1.65m",
        "cat": "atividade",
        "name_pt": "Ciclista",
        "name_en": "Cyclist",
        "name_es": "Ciclista",
        "tag_pt": "Bike",
        "tag_en": "Bike",
        "tag_es": "Bicicleta",
    },
    {
        "id": "Crianca_em_Pe",
        "height": "1.10m",
        "cat": "outros",
        "name_pt": "Criança em Pé",
        "name_en": "Child Standing",
        "name_es": "Niño de Pie",
        "tag_pt": "Kids",
        "tag_en": "Kids",
        "tag_es": "Niños",
    },
    # =========================================================================
    # VEÍCULOS LOW-POLY (ORDEM CRESCENTE DE PORTE)
    # =========================================================================
    {
        "id": "Veiculo_Scooter_Eletrica",
        "height": "1.85m",
        "cat": "veiculo",
        "name_pt": "Scooter Elétrica (Condutor)",
        "name_en": "Electric Scooter (Rider)",
        "name_es": "Scooter Eléctrico (Conductor)",
        "tag_pt": "Duas Rodas",
        "tag_en": "Two Wheels",
        "tag_es": "Dos Ruedas",
    },
    {
        "id": "Veiculo_Mini_Cooper",
        "height": "3.86m",
        "cat": "veiculo",
        "name_pt": "Mini Cooper",
        "name_en": "Mini Cooper",
        "name_es": "Mini Cooper",
        "tag_pt": "Subcompacto",
        "tag_en": "Subcompact",
        "tag_es": "Subcompacto",
    },
    {
        "id": "Veiculo_Compacto_Hatch",
        "height": "4.05m",
        "cat": "veiculo",
        "name_pt": "Compacto Hatch",
        "name_en": "Compact Hatchback",
        "name_es": "Compacto Hatch",
        "tag_pt": "Hatch",
        "tag_en": "Hatch",
        "tag_es": "Hatch",
    },
    {
        "id": "Veiculo_Coupe_Esportivo",
        "height": "4.52m",
        "cat": "veiculo",
        "name_pt": "Porsche 911 Coupé",
        "name_en": "Porsche 911 Coupe",
        "name_es": "Porsche 911 Coupé",
        "tag_pt": "Esportivo",
        "tag_en": "Sports",
        "tag_es": "Deportivo",
    },
    {
        "id": "Veiculo_Eletrico_Crossover",
        "height": "4.63m",
        "cat": "veiculo",
        "name_pt": "Carro Elétrico EV Crossover",
        "name_en": "Electric EV Crossover",
        "name_es": "Carro Eléctrico EV Crossover",
        "tag_pt": "Crossover",
        "tag_en": "Crossover",
        "tag_es": "Crossover",
    },
    {
        "id": "Veiculo_Sedan_Tesla",
        "height": "4.72m",
        "cat": "veiculo",
        "name_pt": "Tesla Model 3",
        "name_en": "Tesla Model 3",
        "name_es": "Tesla Model 3",
        "tag_pt": "Elétrico",
        "tag_en": "Electric",
        "tag_es": "Eléctrico",
    },
    {
        "id": "Veiculo_SUV_Luxo",
        "height": "4.73m",
        "cat": "veiculo",
        "name_pt": "Porsche Macan SUV",
        "name_en": "Porsche Macan SUV",
        "name_es": "Porsche Macan SUV",
        "tag_pt": "SUV Luxo",
        "tag_en": "Luxury SUV",
        "tag_es": "SUV Lujo",
    },
    {
        "id": "Veiculo_Conversivel_BMW",
        "height": "4.75m",
        "cat": "veiculo",
        "name_pt": "BMW Z4 Conversível",
        "name_en": "BMW Z4 Convertible",
        "name_es": "BMW Z4 Descapotable",
        "tag_pt": "Conversível",
        "tag_en": "Convertible",
        "tag_es": "Descapotable",
    },
    {
        "id": "Veiculo_SUV_Urbano",
        "height": "4.75m",
        "cat": "veiculo",
        "name_pt": "SUV Urbano Médio",
        "name_en": "Mid-size Urban SUV",
        "name_es": "SUV Urbano Medio",
        "tag_pt": "SUV Médio",
        "tag_en": "Mid SUV",
        "tag_es": "SUV Medio",
    },
    {
        "id": "Veiculo_Sedan_Executivo",
        "height": "4.85m",
        "cat": "veiculo",
        "name_pt": "Sedan Executivo",
        "name_en": "Executive Sedan",
        "name_es": "Sedán Ejecutivo",
        "tag_pt": "Sedan Grande",
        "tag_en": "Full Sedan",
        "tag_es": "Sedán Grande",
    },
    {
        "id": "Veiculo_Pickup_Cabine_Dupla",
        "height": "5.35m",
        "cat": "veiculo",
        "name_pt": "Pickup Cabine Dupla",
        "name_en": "Double-Cab Pickup",
        "name_es": "Pickup Doble Cabina",
        "tag_pt": "Utilitário",
        "tag_en": "Truck",
        "tag_es": "Utilitario",
    },
    {
        "id": "Veiculo_Van_Furgao",
        "height": "5.90m",
        "cat": "veiculo",
        "name_pt": "Van de Carga / Furgão",
        "name_en": "Cargo Van / Delivery",
        "name_es": "Furgoneta de Carga",
        "tag_pt": "Comercial",
        "tag_en": "Commercial",
        "tag_es": "Comercial",
    },
    {
        "id": "Veiculo_Caminhao_Urbano",
        "height": "7.20m",
        "cat": "veiculo",
        "name_pt": "Caminhão Urbano (VUC)",
        "name_en": "Urban Light Truck (VUC)",
        "name_es": "Camión Urbano (VUC)",
        "tag_pt": "Carga Leve",
        "tag_en": "Light Cargo",
        "tag_es": "Carga Ligera",
    },
    {
        "id": "Veiculo_Onibus_Urbano",
        "height": "12.50m",
        "cat": "veiculo",
        "name_pt": "Ônibus Urbano 12.5m",
        "name_en": "Urban Transit Bus 12.5m",
        "name_es": "Autobús Urbano 12.5m",
        "tag_pt": "Coletivo",
        "tag_en": "Transit",
        "tag_es": "Colectivo",
    },
    # --- VASOS / PLANTERS (EXTREMELY LOW POLY) ---
    {
        "id": "Vaso_Mesa_Pequeno",
        "height": "0.25m",
        "cat": "vasos",
        "name_pt": "Vaso de Mesa Pequeno",
        "name_en": "Small Table Pot",
        "name_es": "Maceta de Mesa Pequeña",
        "tag_pt": "Pequeno",
        "tag_en": "Small",
        "tag_es": "Pequeña",
    },
    {
        "id": "Vaso_Cilindrico_Medio",
        "height": "0.66m",
        "cat": "vasos",
        "name_pt": "Vaso Cilíndrico Médio",
        "name_en": "Medium Cylinder Planter",
        "name_es": "Maceta Cilíndrica Mediana",
        "tag_pt": "Médio",
        "tag_en": "Medium",
        "tag_es": "Mediana",
    },
    {
        "id": "Vaso_Bojudo_Grande",
        "height": "1.38m",
        "cat": "vasos",
        "name_pt": "Vaso Bojudo Grande",
        "name_en": "Large Belly Planter",
        "name_es": "Maceta Redonda Grande",
        "tag_pt": "Grande",
        "tag_en": "Large",
        "tag_es": "Grande",
    },
    {
        "id": "Vaso_Jardineira_Retangular",
        "height": "0.90m",
        "cat": "vasos",
        "name_pt": "Jardineira Retangular",
        "name_en": "Rectangular Trough Planter",
        "name_es": "Jardinera Rectangular",
        "tag_pt": "Jardineira",
        "tag_en": "Trough",
        "tag_es": "Jardinera",
    },
    {
        "id": "Vaso_Arvore_Pequena",
        "height": "2.06m",
        "cat": "vasos",
        "name_pt": "Vaso com Arvoreta",
        "name_en": "Small Tree Planter",
        "name_es": "Maceta con Árbol Pequeño",
        "tag_pt": "Arvoreta",
        "tag_en": "Tree Pot",
        "tag_es": "Árbol",
    },
    {
        "id": "Vaso_Palmeira_Areca",
        "height": "1.42m",
        "cat": "vasos",
        "name_pt": "Vaso Palmeira Areca",
        "name_en": "Areca Palm Planter",
        "name_es": "Maceta Palmera Areca",
        "tag_pt": "Palmeira",
        "tag_en": "Palm",
        "tag_es": "Palmera",
    },
    {
        "id": "Vaso_Bananeira",
        "height": "1.78m",
        "cat": "vasos",
        "name_pt": "Vaso com Bananeira",
        "name_en": "Banana Plant Planter",
        "name_es": "Maceta con Banano",
        "tag_pt": "Bananeira",
        "tag_en": "Banana",
        "tag_es": "Banano",
    },
    {
        "id": "Vaso_Ficus_Lyrata",
        "height": "1.96m",
        "cat": "vasos",
        "name_pt": "Vaso Ficus Lyrata",
        "name_en": "Fiddle Leaf Fig Planter",
        "name_es": "Maceta Ficus Lyrata",
        "tag_pt": "Ficus",
        "tag_en": "Ficus",
        "tag_es": "Ficus",
    },
    {
        "id": "Vaso_Oliveira",
        "height": "1.66m",
        "cat": "vasos",
        "name_pt": "Vaso com Oliveira",
        "name_en": "Olive Tree Planter",
        "name_es": "Maceta con Olivo",
        "tag_pt": "Oliveira",
        "tag_en": "Olive",
        "tag_es": "Olivo",
    },
    {
        "id": "Vaso_Palmeira_Phoenix",
        "height": "1.86m",
        "cat": "vasos",
        "name_pt": "Vaso Palmeira Phoenix",
        "name_en": "Phoenix Palm Planter",
        "name_es": "Maceta Palmera Phoenix",
        "tag_pt": "Phoenix",
        "tag_en": "Phoenix",
        "tag_es": "Phoenix",
    },
    {
        "id": "Vaso_Rabo_de_Cavalo",
        "height": "1.13m",
        "cat": "vasos",
        "name_pt": "Vaso Pata de Elefante",
        "name_en": "Ponytail Palm Planter",
        "name_es": "Maceta Pata de Elefante",
        "tag_pt": "Rabo Cavalo",
        "tag_en": "Ponytail",
        "tag_es": "Pata Elef.",
    },
    # --- MOBILIÁRIO DE VARANDA (EXTREMELY LOW POLY) ---
    {
        "id": "Varanda_Poltrona",
        "height": "0.82m",
        "cat": "varanda",
        "name_pt": "Poltrona de Varanda",
        "name_en": "Balcony Armchair",
        "name_es": "Sillón de Terraza",
        "tag_pt": "Assento",
        "tag_en": "Lounge",
        "tag_es": "Asiento",
    },
    {
        "id": "Varanda_Sofa_2L",
        "height": "0.79m",
        "cat": "varanda",
        "name_pt": "Sofá de Varanda 2 Lug.",
        "name_en": "2-Seater Balcony Sofa",
        "name_es": "Sofá de Terraza 2 Plazas",
        "tag_pt": "Sofá 2L",
        "tag_en": "2-Seater",
        "tag_es": "Sofá 2P",
    },
    {
        "id": "Varanda_Sofa_L",
        "height": "0.81m",
        "cat": "varanda",
        "name_pt": "Sofá em L para Varanda",
        "name_en": "L-Shape Balcony Sofa",
        "name_es": "Sofá en L para Terraza",
        "tag_pt": "Sofá L",
        "tag_en": "Sectional",
        "tag_es": "Sofá L",
    },
    {
        "id": "Varanda_Mesa_Centro",
        "height": "0.38m",
        "cat": "varanda",
        "name_pt": "Mesa de Centro Varanda",
        "name_en": "Balcony Coffee Table",
        "name_es": "Mesa de Centro Terraza",
        "tag_pt": "Mesa",
        "tag_en": "Table",
        "tag_es": "Mesa",
    },
    {
        "id": "Varanda_Mesa_Bistro_Conj",
        "height": "0.82m",
        "cat": "varanda",
        "name_pt": "Conjunto Bistrô (Mesa+2)",
        "name_en": "Bistro Table & 2 Chairs",
        "name_es": "Conjunto Bistró (Mesa+2)",
        "tag_pt": "Bistrô",
        "tag_en": "Bistro",
        "tag_es": "Bistró",
    },
    {
        "id": "Varanda_Espreguicadeira",
        "height": "0.66m",
        "cat": "varanda",
        "name_pt": "Espreguiçadeira",
        "name_en": "Sun Lounger",
        "name_es": "Tumbona",
        "tag_pt": "Chaise",
        "tag_en": "Lounger",
        "tag_es": "Tumbona",
    },
    {
        "id": "Varanda_Poltrona_Suspensa",
        "height": "1.88m",
        "cat": "varanda",
        "name_pt": "Poltrona Suspensa (Egg)",
        "name_en": "Hanging Egg Chair",
        "name_es": "Sillón Colgante (Egg)",
        "tag_pt": "Suspensa",
        "tag_en": "Hanging",
        "tag_es": "Colgante",
    },
    {
        "id": "Varanda_Ombrelone",
        "height": "2.46m",
        "cat": "varanda",
        "name_pt": "Ombrelone de Varanda",
        "name_en": "Patio Umbrella",
        "name_es": "Sombrilla de Terraza",
        "tag_pt": "Ombrelone",
        "tag_en": "Parasol",
        "tag_es": "Sombrilla",
    },
    {
        "id": "Varanda_Mesa_Redonda_4L",
        "height": "0.86m",
        "cat": "varanda",
        "name_pt": "Mesa Redonda 4 Lug.",
        "name_en": "Round Table 4 Seats",
        "name_es": "Mesa Redonda 4 Plazas",
        "tag_pt": "Mesa 4L",
        "tag_en": "4 Seats",
        "tag_es": "Mesa 4P",
    },
    {
        "id": "Varanda_Mesa_Quadrada_3L",
        "height": "0.86m",
        "cat": "varanda",
        "name_pt": "Mesa Quadrada 3 Lug.",
        "name_en": "Square Table 3 Seats",
        "name_es": "Mesa Cuadrada 3 Plazas",
        "tag_pt": "Mesa 3L",
        "tag_en": "3 Seats",
        "tag_es": "Mesa 3P",
    },
    {
        "id": "Varanda_Mesa_Quadrada_4L",
        "height": "0.86m",
        "cat": "varanda",
        "name_pt": "Mesa Quadrada 4 Lug.",
        "name_en": "Square Table 4 Seats",
        "name_es": "Mesa Cuadrada 4 Plazas",
        "tag_pt": "Mesa 4L",
        "tag_en": "4 Seats",
        "tag_es": "Mesa 4P",
    },
    {
        "id": "Varanda_Mesa_Retangular_6L",
        "height": "0.86m",
        "cat": "varanda",
        "name_pt": "Mesa Retangular 6 Lug.",
        "name_en": "Rect. Table 6 Seats",
        "name_es": "Mesa Rect. 6 Plazas",
        "tag_pt": "Mesa 6L",
        "tag_en": "6 Seats",
        "tag_es": "Mesa 6P",
    },
    {
        "id": "Varanda_Mesa_Jantar_5L",
        "height": "0.86m",
        "cat": "varanda",
        "name_pt": "Mesa Jantar 5 Lug.",
        "name_en": "Dining Table 5 Seats",
        "name_es": "Mesa Comedor 5 Plazas",
        "tag_pt": "Jantar 5L",
        "tag_en": "5 Seats",
        "tag_es": "5 Plazas",
    },
    {
        "id": "Varanda_Mesa_Jantar_8L",
        "height": "0.86m",
        "cat": "varanda",
        "name_pt": "Mesa Jantar 8 Lug.",
        "name_en": "Dining Table 8 Seats",
        "name_es": "Mesa Comedor 8 Plazas",
        "tag_pt": "Jantar 8L",
        "tag_en": "8 Seats",
        "tag_es": "8 Plazas",
    },
    {
        "id": "Varanda_Namoradeira_Sunbed",
        "height": "0.78m",
        "cat": "varanda",
        "name_pt": "Namoradeira / Sunbed",
        "name_en": "Round Sunbed / Daybed",
        "name_es": "Daybed / Sunbed Redonda",
        "tag_pt": "Sunbed",
        "tag_en": "Sunbed",
        "tag_es": "Sunbed",
    },
    {
        "id": "Varanda_Ombrelone_Quadrado",
        "height": "2.48m",
        "cat": "varanda",
        "name_pt": "Ombrelone Quadrado",
        "name_en": "Square Patio Umbrella",
        "name_es": "Sombrilla Cuadrada",
        "tag_pt": "Ombrelone",
        "tag_en": "Parasol",
        "tag_es": "Sombrilla",
    },
    # --- ÁRVORES & PALMEIRAS (EXTREMELY LOW POLY) ---
    {
        "id": "Arvore_Pequena",
        "height": "2.74m",
        "cat": "arvores",
        "name_pt": "Árvore Porte Pequeno",
        "name_en": "Small Tree",
        "name_es": "Árbol Pequeño",
        "tag_pt": "Árvore P",
        "tag_en": "Small",
        "tag_es": "Pequeño",
    },
    {
        "id": "Arvore_Media",
        "height": "5.05m",
        "cat": "arvores",
        "name_pt": "Árvore Porte Médio",
        "name_en": "Medium Tree",
        "name_es": "Árbol Mediano",
        "tag_pt": "Árvore M",
        "tag_en": "Medium",
        "tag_es": "Mediano",
    },
    {
        "id": "Arvore_Grande",
        "height": "7.65m",
        "cat": "arvores",
        "name_pt": "Árvore Porte Grande",
        "name_en": "Large Tree",
        "name_es": "Árbol Grande",
        "tag_pt": "Árvore G",
        "tag_en": "Large",
        "tag_es": "Grande",
    },
    {
        "id": "Arvore_Cipreste",
        "height": "6.00m",
        "cat": "arvores",
        "name_pt": "Cipreste Vertical",
        "name_en": "Cypress Tree",
        "name_es": "Ciprés Vertical",
        "tag_pt": "Cipreste",
        "tag_en": "Cypress",
        "tag_es": "Ciprés",
    },
    {
        "id": "Arvore_Frondosa_Copa_Larga",
        "height": "6.07m",
        "cat": "arvores",
        "name_pt": "Árvore Copa Larga",
        "name_en": "Wide Canopy Tree",
        "name_es": "Árbol Copa Ancha",
        "tag_pt": "Copa Larga",
        "tag_en": "Canopy",
        "tag_es": "Copa Ancha",
    },
    {
        "id": "Palmeira_Pequena",
        "height": "2.56m",
        "cat": "arvores",
        "name_pt": "Palmeira Pequena",
        "name_en": "Small Palm Tree",
        "name_es": "Palmera Pequeña",
        "tag_pt": "Palmeira P",
        "tag_en": "Palm S",
        "tag_es": "Palmera P",
    },
    {
        "id": "Palmeira_Areca_Touceira",
        "height": "3.01m",
        "cat": "arvores",
        "name_pt": "Palmeira Areca Touceira",
        "name_en": "Areca Palm Cluster",
        "name_es": "Palmera Areca Grupo",
        "tag_pt": "Areca",
        "tag_en": "Areca",
        "tag_es": "Areca",
    },
    {
        "id": "Arvore_Tilia_Copa_Cheia",
        "height": "7.84m",
        "cat": "arvores",
        "name_pt": "Árvore Tília Copa Cheia",
        "name_en": "Linden Full Canopy Tree",
        "name_es": "Árbol Tilo Copa Llena",
        "tag_pt": "Copa Cheia",
        "tag_en": "Full Crown",
        "tag_es": "Copa Llena",
    },
    {
        "id": "Palmeira_Syagrus_Jeriva",
        "height": "6.54m",
        "cat": "arvores",
        "name_pt": "Palmeira Jerivá (Syagrus)",
        "name_en": "Queen Palm (Syagrus)",
        "name_es": "Palmera Jerivá (Syagrus)",
        "tag_pt": "Syagrus",
        "tag_en": "Syagrus",
        "tag_es": "Syagrus",
    },
    {
        "id": "Palmeira_Phoenix_Solo",
        "height": "3.09m",
        "cat": "arvores",
        "name_pt": "Palmeira Phoenix Jardim",
        "name_en": "Garden Phoenix Palm",
        "name_es": "Palmera Phoenix Jardín",
        "tag_pt": "Phoenix",
        "tag_en": "Phoenix",
        "tag_es": "Phoenix",
    },
    # --- MOBILIÁRIO URBANO (EXTREMELY LOW POLY) ---
    {
        "id": "Urbano_Poste_Pedestre",
        "height": "3.56m",
        "cat": "urbano",
        "name_pt": "Poste Pedestre",
        "name_en": "Pedestrian Lamp Post",
        "name_es": "Farola Peatonal",
        "tag_pt": "Poste",
        "tag_en": "Lamp",
        "tag_es": "Farola",
    },
    {
        "id": "Urbano_Poste_Rua",
        "height": "7.26m",
        "cat": "urbano",
        "name_pt": "Poste de Rua",
        "name_en": "Street Light Pole",
        "name_es": "Poste de Calle",
        "tag_pt": "Poste",
        "tag_en": "Streetlight",
        "tag_es": "Poste",
    },
    {
        "id": "Urbano_Banco_Praca",
        "height": "0.84m",
        "cat": "urbano",
        "name_pt": "Banco de Praça",
        "name_en": "Park Bench w/ Back",
        "name_es": "Banco de Plaza",
        "tag_pt": "Banco",
        "tag_en": "Bench",
        "tag_es": "Banco",
    },
    {
        "id": "Urbano_Banco_Sem_Encosto",
        "height": "0.45m",
        "cat": "urbano",
        "name_pt": "Banco Sem Encosto",
        "name_en": "Backless Bench",
        "name_es": "Banco Sin Respaldo",
        "tag_pt": "Banco",
        "tag_en": "Bench",
        "tag_es": "Banco",
    },
    {
        "id": "Urbano_Lixeira_Simples",
        "height": "0.92m",
        "cat": "urbano",
        "name_pt": "Lixeira Urbana",
        "name_en": "Street Trash Bin",
        "name_es": "Papelera Urbana",
        "tag_pt": "Lixeira",
        "tag_en": "Bin",
        "tag_es": "Papelera",
    },
    {
        "id": "Urbano_Lixeira_Seletiva",
        "height": "0.94m",
        "cat": "urbano",
        "name_pt": "Lixeira Coleta Seletiva",
        "name_en": "Recycling Bins (3x)",
        "name_es": "Contenedor Selectivo",
        "tag_pt": "Seletiva",
        "tag_en": "Recycling",
        "tag_es": "Reciclaje",
    },
    # --- PETS / CÃES ---
    {
        "id": "Cao_Pequeno_Em_Pe",
        "height": "0.36m",
        "cat": "pets",
        "name_pt": "Cão Pequeno em Pé",
        "name_en": "Small Dog Standing",
        "name_es": "Perro Pequeño de Pie",
        "tag_pt": "Pequeno",
        "tag_en": "Small",
        "tag_es": "Pequeño",
    },
    {
        "id": "Cao_Pequeno_Sentado",
        "height": "0.38m",
        "cat": "pets",
        "name_pt": "Cão Pequeno Sentado",
        "name_en": "Small Dog Sitting",
        "name_es": "Perro Pequeño Sentado",
        "tag_pt": "Pequeno",
        "tag_en": "Small",
        "tag_es": "Pequeño",
    },
    {
        "id": "Cao_Pequeno_Deitado",
        "height": "0.26m",
        "cat": "pets",
        "name_pt": "Cão Pequeno Deitado",
        "name_en": "Small Dog Lying",
        "name_es": "Perro Pequeño Acostado",
        "tag_pt": "Pequeno",
        "tag_en": "Small",
        "tag_es": "Pequeño",
    },
    {
        "id": "Cao_Medio_Em_Pe",
        "height": "0.56m",
        "cat": "pets",
        "name_pt": "Cão Médio em Pé",
        "name_en": "Medium Dog Standing",
        "name_es": "Perro Mediano de Pie",
        "tag_pt": "Médio",
        "tag_en": "Medium",
        "tag_es": "Mediano",
    },
    {
        "id": "Cao_Medio_Sentado",
        "height": "0.60m",
        "cat": "pets",
        "name_pt": "Cão Médio Sentado",
        "name_en": "Medium Dog Sitting",
        "name_es": "Perro Mediano Sentado",
        "tag_pt": "Médio",
        "tag_en": "Medium",
        "tag_es": "Mediano",
    },
    {
        "id": "Cao_Medio_Deitado",
        "height": "0.38m",
        "cat": "pets",
        "name_pt": "Cão Médio Deitado",
        "name_en": "Medium Dog Lying",
        "name_es": "Perro Mediano Acostado",
        "tag_pt": "Médio",
        "tag_en": "Medium",
        "tag_es": "Mediano",
    },
    {
        "id": "Cao_Grande_Em_Pe",
        "height": "0.78m",
        "cat": "pets",
        "name_pt": "Cão Grande em Pé",
        "name_en": "Large Dog Standing",
        "name_es": "Perro Grande de Pie",
        "tag_pt": "Grande",
        "tag_en": "Large",
        "tag_es": "Grande",
    },
    {
        "id": "Cao_Grande_Sentado",
        "height": "0.82m",
        "cat": "pets",
        "name_pt": "Cão Grande Sentado",
        "name_en": "Large Dog Sitting",
        "name_es": "Perro Grande Sentado",
        "tag_pt": "Grande",
        "tag_en": "Large",
        "tag_es": "Grande",
    },
    {
        "id": "Cao_Grande_Deitado",
        "height": "0.52m",
        "cat": "pets",
        "name_pt": "Cão Grande Deitado",
        "name_en": "Large Dog Lying",
        "name_es": "Perro Grande Acostado",
        "tag_pt": "Grande",
        "tag_en": "Large",
        "tag_es": "Grande",
    }
]

DUMMY_LAYER_NAME = "_AI_Reference_Dummies"

def get_assets_directory():
    """Retorna o diretório válido de assets .max e thumbnails."""
    local_pkg = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets", "scales"))
    if os.path.exists(local_pkg):
        return local_pkg
    # Se estiver no root
    local_pkg_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "assets", "scales"))
    if os.path.exists(local_pkg_root):
        return local_pkg_root
    if os.path.exists(ASSETS_DIR):
        return ASSETS_DIR
    return None

def get_model_file_path(model_id):
    """Retorna o caminho completo do arquivo .max correspondente."""
    base = get_assets_directory()
    if not base:
        return None
    p = os.path.join(base, f"{model_id}.max")
    return p if os.path.exists(p) else None

def get_model_thumbnail_path(model_id, style="trans"):
    """Retorna o caminho da thumbnail oficial em PNG transparente."""
    base = get_assets_directory()
    if not base:
        return None
    p = os.path.join(base, "Renders_Transparente", f"{model_id}.png")
    if os.path.exists(p):
        return p
    # Fallback na raiz de assets
    root_p = os.path.join(base, f"{model_id}.png")
    return root_p if os.path.exists(root_p) else None

def get_localized_model_info(model_id, lang="pt"):
    """Retorna dicionário com os campos de nome e tag traduzidos."""
    for m in MODELS_METADATA:
        if m["id"] == model_id:
            lang_key = lang if lang in ["pt", "en", "es"] else "pt"
            return {
                "id": m["id"],
                "name": m.get(f"name_{lang_key}", m.get("name_pt", m["id"])),
                "height": m["height"],
                "cat": m["cat"],
                "tag": m.get(f"tag_{lang_key}", m.get("tag_pt", ""))
            }
    return None

def get_localized_node_prefix(model_id, lang="pt"):
    """
    Retorna o prefixo de nomenclatura do objeto 3ds Max no idioma selecionado.
    Ex:
      lang='en', model_id='Homem_em_Pe' -> 'AI_Scale_Standing_Man'
      lang='pt', model_id='Homem_em_Pe' -> 'AI_Scale_Homem_em_Pe'
      lang='es', model_id='Homem_em_Pe' -> 'AI_Scale_Hombre_de_Pie'
    """
    info = get_localized_model_info(model_id, lang=lang)
    raw_name = info["name"] if info else model_id
    nfkd = unicodedata.normalize('NFKD', raw_name)
    ascii_name = ''.join([c for c in nfkd if not unicodedata.combining(c)])
    clean_name = re.sub(r'[^a-zA-Z0-9]+', '_', ascii_name).strip('_')
    return f"AI_Scale_{clean_name}"

def _scale_visibility_script(visibility):
    value = float(visibility)
    if not 0.0 <= value <= 1.0:
        raise ValueError("Visibility must be between 0 and 1.")
    if value == 1.0:
        return ""
    return f"""
        for n in mNodes where isValidNode n and
            (not n.inheritVisibility or (findItem mNodes n.parent) == 0) do (
            n.visibility = bezier_float()
            with animate off (n.visibility.controller.value = {value})
        )
    """


def merge_scale_model(model_id, floor_z=0.0, replace_selected=False, lang="pt", *, visibility=1.0):
    """
    Executa o Merge do modelo .max no 3ds Max:
    - Coloca os pés no floor_z.
    - Se houver objeto selecionado e replace_selected for True, substitui mantendo pos/rot.
    - Se houver objeto selecionado que não é dummy, posiciona no centro dele.
    - Se nada estiver selecionado, posiciona no centro da viewport ou [0,0,floor_z].
    - Coloca o objeto na layer oficial _AI_Reference_Dummies.
    - Nomeia o objeto conforme o idioma selecionado (PT, EN ou ES).
    """
    if rt is None:
        return {"success": False, "error": "PyMXS runtime (rt) not available."}
        
    max_file = get_model_file_path(model_id)
    if not max_file:
        return {"success": False, "error": f"Arquivo .max para '{model_id}' não encontrado em {ASSETS_DIR}"}
        
    try:
        norm_file = max_file.replace("\\", "/")
        node_prefix = get_localized_node_prefix(model_id, lang=lang)
        
        ms_code = f"""
        (
            theHold.Begin()
            
            local posX = 0.0
            local posY = 0.0
            local targetZ = 100000.0
            local rotZ = 0.0
            local hasTarget = false
            local sel = selection as array
            
            if sel.count > 0 then (
                local target = sel[1]
                posX = target.pos.x
                posY = target.pos.y
                targetZ = target.pos.z + 10.0
                rotZ = target.rotation.z_rotation
                hasTarget = true
                
                -- Se for substituição de uma escala existente
                if {str(replace_selected).lower()} and target.layer != undefined and target.layer.name == "{DUMMY_LAYER_NAME}" then (
                    delete target
                )
            ) else (
                local cam = viewport.getCamera()
                if cam != undefined then (
                    local cam_tm = cam.transform
                    local fwd = -cam_tm.row3
                    local target_pt = cam.pos + fwd * 350.0
                    posX = target_pt.x
                    posY = target_pt.y
                    hasTarget = true
                )
            )
            
            local maxFile = @"{norm_file}"
            local mNodes = #()
            local ok = mergeMAXFile maxFile #("{model_id}") #mergeDups #useMergedMtlDups #noRedraw mergedNodes:&mNodes
            
            if ok and mNodes.count > 0 then (
                local mainObj = mNodes[1]
                mainObj.name = uniqueName "{node_prefix}"
                
                -- Garante que todos os nós mesclados estejam 100% visíveis e destravados
                for n in mNodes where isValidNode n do (
                    n.isHidden = false
                    n.isFrozen = false
                )
                
                -- Alinha o pivot estritamente na base dos pés/rodas
                mainObj.pivot = [mainObj.pos.x, mainObj.pos.y, mainObj.min.z]
                
                -- Raycast vertical para detectar superfície logo abaixo (respeitando sobreposições)
                local downRay = ray [posX, posY, targetZ] [0, 0, -1]
                local bestHitZ = -1e9
                local foundHit = false
                for s in geometry where s != mainObj and not s.isHidden and not (matchPattern s.name pattern:"AI_*") do (
                    local h = intersectRay s downRay
                    if h != undefined and h.pos.z > bestHitZ do (
                        bestHitZ = h.pos.z
                        foundHit = true
                    )
                )
                
                local finalZ = if foundHit then bestHitZ else {float(floor_z)}
                mainObj.pos = [posX, posY, finalZ]
                
                if rotZ != 0.0 do (
                    about [mainObj.pos.x, mainObj.pos.y, mainObj.pos.z] rotate mainObj (eulerangles 0 0 rotZ)
                )
                
                local l = LayerManager.getLayerFromName "{DUMMY_LAYER_NAME}"
                if l == undefined do l = LayerManager.newLayerFromName "{DUMMY_LAYER_NAME}"
                l.isHidden = false
                l.isFrozen = false
                l.addNode mainObj
                {_scale_visibility_script(visibility)}
                
                -- Limpa layer temporária People_Scale do arquivo de origem se vazia
                local oldL = LayerManager.getLayerFromName "People_Scale"
                if oldL != undefined do (
                    local pNodes = #()
                    oldL.nodes &pNodes
                    if pNodes.count == 0 do LayerManager.deleteLayerByName "People_Scale"
                )
                
                theHold.Accept "Merge AI Scale Person"
                select mainObj
                completeRedraw()
                mainObj.name
            ) else (
                theHold.Cancel()
                undefined
            )
        )
        """
        res = rt.execute(ms_code)
        if res:
            return {
                "success": True,
                "dummy_name": str(res),
                "model_id": model_id,
                "floor_z": float(floor_z)
            }
        else:
            return {"success": False, "error": f"Falha ao mesclar o nó '{model_id}' do arquivo .max."}
            
    except Exception as e:
        return {"success": False, "error": str(e)}

def drop_scale_model_at_screen_pos(model_id, screen_x, screen_y, floor_z=0.0, lang="pt", floor_only=False, *, visibility=1.0):
    """
    Realiza o drop interativo da escala na viewport do 3ds Max a partir de coordenadas globais de tela (screen_x, screen_y).
    Dispara o raycast na viewport correspondente, detecta a malha (calçada, rua, rampa, piso),
    pousa a sola do sapato na superfície e trava a rotação em Z-Up vertical (0 pitch/roll).
    Se floor_only=True, ignora geometrias e projeta diretamente no plano Z=floor_z (ideal sob lajes/coberturas).
    """
    if rt is None:
        return {"success": False, "error": "PyMXS runtime (rt) not available."}
        
    max_file = get_model_file_path(model_id)
    if not max_file:
        return {"success": False, "error": f"Arquivo .max para '{model_id}' não encontrado em {ASSETS_DIR}"}
        
    try:
        norm_file = max_file.replace("\\", "/")
        node_prefix = get_localized_node_prefix(model_id, lang=lang)
        floor_only_ms = "true" if floor_only else "false"
        
        ms_code = f"""
        (
            local screenX = {int(screen_x)}
            local screenY = {int(screen_y)}
            local floorZ = {float(floor_z)}
            local floorOnly = {floor_only_ms}
            
            -- Localiza qual viewport contém a coordenada do cursor (testa a ativa primeiro)
            local foundVP = false
            local vpRect = undefined
            
            local curHWND = viewport.getHWND()
            local curBox = windows.getWindowPos curHWND
            if screenX >= curBox.x and screenX <= (curBox.x + curBox.w) and screenY >= curBox.y and screenY <= (curBox.y + curBox.h) then (
                foundVP = true
                vpRect = curBox
            ) else (
                for i = 1 to viewport.numViews do (
                    viewport.activeViewport = i
                    local vpHWND = viewport.getHWND()
                    local rBox = windows.getWindowPos vpHWND
                    if screenX >= rBox.x and screenX <= (rBox.x + rBox.w) and screenY >= rBox.y and screenY <= (rBox.y + rBox.h) do (
                        foundVP = true
                        vpRect = rBox
                        exit
                    )
                )
            )
            
            if foundVP and vpRect != undefined then (
                theHold.Begin()
                
                local localX = screenX - vpRect.x
                local localY = screenY - vpRect.y
                local viewRay = mapScreenToWorldRay [localX, localY]
                
                local bestDist = 1e9
                local hitPt = undefined
                local hitObj = undefined
                
                if not floorOnly do (
                    for o in geometry where not o.isHidden and not o.xray and not (matchPattern o.name pattern:"AI_*") do (
                        local h = intersectRay o viewRay
                        if h != undefined do (
                            local d = distance viewRay.pos h.pos
                            if d < bestDist do (
                                bestDist = d
                                hitPt = h.pos
                                hitObj = o
                            )
                        )
                    )
                )
                
                local finalPos = [0.0, 0.0, floorZ]
                if hitPt != undefined then (
                    finalPos = hitPt
                ) else (
                    if viewRay.dir.z != 0.0 then (
                        local t = (floorZ - viewRay.pos.z) / viewRay.dir.z
                        if t > 0.0 do finalPos = viewRay.pos + viewRay.dir * t
                    )
                )
                
                local maxFile = @"{norm_file}"
                local mNodes = #()
                local ok = mergeMAXFile maxFile #("{model_id}") #mergeDups #useMergedMtlDups #noRedraw mergedNodes:&mNodes
                
                if ok and mNodes.count > 0 then (
                    local mainObj = mNodes[1]
                    mainObj.name = uniqueName "{node_prefix}"
                    
                    for n in mNodes where isValidNode n do (
                        n.isHidden = false
                        n.isFrozen = false
                    )
                    
                    mainObj.pivot = [mainObj.pos.x, mainObj.pos.y, mainObj.min.z]
                    
                    -- Usa a elevação exata detectada pelo raycast da câmera (permite colocar embaixo de superfícies sobrepostas)
                    local landingZ = finalPos.z
                    if hitObj != undefined and isValidNode hitObj do (
                        local downRay = ray [finalPos.x, finalPos.y, finalPos.z + 2.0] [0, 0, -1]
                        local gh = intersectRay hitObj downRay
                        if gh != undefined do landingZ = gh.pos.z
                    )
                    mainObj.pos = [finalPos.x, finalPos.y, landingZ]
                    
                    local curRotZ = mainObj.rotation.z_rotation
                    mainObj.rotation = eulerangles 0 0 curRotZ
                    
                    local l = LayerManager.getLayerFromName "{DUMMY_LAYER_NAME}"
                    if l == undefined do l = LayerManager.newLayerFromName "{DUMMY_LAYER_NAME}"
                    l.isHidden = false
                    l.isFrozen = false
                    l.addNode mainObj
                    {_scale_visibility_script(visibility)}
                    
                    local oldL = LayerManager.getLayerFromName "People_Scale"
                    if oldL != undefined do (
                        local pNodes = #()
                        oldL.nodes &pNodes
                        if pNodes.count == 0 do LayerManager.deleteLayerByName "People_Scale"
                    )
                    
                    theHold.Accept "Drop AI Scale Person"
                    select mainObj
                    completeRedraw()
                    mainObj.name
                ) else (
                    theHold.Cancel()
                    undefined
                )
            ) else (
                undefined
            )
        )
        """
        res = rt.execute(ms_code)
        if res:
            return {"success": True, "dummy_name": str(res), "model_id": model_id}
        else:
            return {"success": False, "error": "Cursor fora da viewport ativa."}
    except Exception as e:
        return {"success": False, "error": str(e)}

def rotate_selected_to_camera():
    """Gira a pessoa selecionada de frente para a câmera ativa."""
    if rt is None:
        return {"success": False, "error": "PyMXS não disponível."}
    try:
        ms_code = """
        (
            local cam = viewport.getCamera()
            local sel = selection as array
            if cam != undefined and sel.count > 0 then (
                theHold.Begin()
                for o in sel do (
                    local dir = normalize (cam.pos - o.pos)
                    local ang = atan2 dir.y dir.x
                    o.rotation = eulerangles 0 0 (ang - 90.0)
                )
                theHold.Accept "Rotate Scale to Camera"
                completeRedraw()
                true
            ) else false
        )
        """
        ok = rt.execute(ms_code)
        return {"success": bool(ok)}
    except Exception as e:
        return {"success": False, "error": str(e)}

def delete_all_scale_dummies():
    """Remove todos os manequins/escalas da layer oficial."""
    if rt is None:
        return {"success": False, "error": "PyMXS não disponível."}
    try:
        ms_code = f"""
        (
            theHold.Begin()
            local l = LayerManager.getLayerFromName "{DUMMY_LAYER_NAME}"
            local count = 0
            if l != undefined do (
                local nodesArr = #()
                l.nodes &nodesArr
                count = nodesArr.count
                delete nodesArr
            )
            theHold.Accept "Clear AI Scale Dummies"
            completeRedraw()
            count
        )
        """
        count = rt.execute(ms_code)
        return {"success": True, "count": int(count) if count else 0}
    except Exception as e:
        return {"success": False, "error": str(e)}


DRAG_PREVIEW_NODE_NAME = "__ES_Drag_Preview__"


def begin_drag_preview(model_id):
    """Cria um nó fantasma temporário (fora do Undo) para preview em tempo real durante o drag."""
    if rt is None:
        return False
    max_file = get_model_file_path(model_id)
    if not max_file:
        return False
    try:
        norm_file = max_file.replace("\\", "/")
        ms_code = f"""
        (
            undo off (
                local old = getNodeByName "{DRAG_PREVIEW_NODE_NAME}"
                if old != undefined and isValidNode old do delete old
                local mNodes = #()
                local ok = mergeMAXFile @"{norm_file}" #("{model_id}") #mergeDups #useMergedMtlDups #noRedraw mergedNodes:&mNodes
                if ok and mNodes.count > 0 then (
                    local p = mNodes[1]
                    p.name = "{DRAG_PREVIEW_NODE_NAME}"
                    p.pivot = [p.pos.x, p.pos.y, p.min.z]
                    p.xray = true
                    p.wirecolor = (color 63 184 175)
                    p.isFrozen = true
                    p.isHidden = true
                    true
                ) else false
            )
        )
        """
        return bool(rt.execute(ms_code))
    except Exception:
        return False


def update_drag_preview(screen_x, screen_y, floor_z=0.0, floor_only=False):
    """Atualiza a posição do nó fantasma na viewport sob o cursor (sem poluir o Undo)."""
    if rt is None:
        return False
    try:
        floor_only_ms = "true" if floor_only else "false"
        ms_code = f"""
        (
            local p = getNodeByName "{DRAG_PREVIEW_NODE_NAME}"
            if p != undefined and isValidNode p then (
                undo off (
                    local screenX = {int(screen_x)}
                    local screenY = {int(screen_y)}
                    local floorZ = {float(floor_z)}
                    local floorOnly = {floor_only_ms}
                    local foundVP = false
                    local vpRect = undefined

                    local curHWND = viewport.getHWND()
                    local curBox = windows.getWindowPos curHWND
                    if screenX >= curBox.x and screenX <= (curBox.x + curBox.w) and screenY >= curBox.y and screenY <= (curBox.y + curBox.h) then (
                        foundVP = true
                        vpRect = curBox
                    ) else (
                        for i = 1 to viewport.numViews do (
                            viewport.activeViewport = i
                            local vpHWND = viewport.getHWND()
                            local rBox = windows.getWindowPos vpHWND
                            if screenX >= rBox.x and screenX <= (rBox.x + rBox.w) and screenY >= rBox.y and screenY <= (rBox.y + rBox.h) do (
                                foundVP = true
                                vpRect = rBox
                                exit
                            )
                        )
                    )

                    if foundVP and vpRect != undefined then (
                        local localX = screenX - vpRect.x
                        local localY = screenY - vpRect.y
                        local viewRay = mapScreenToWorldRay [localX, localY]
                        local bestDist = 1e9
                        local hitPt = undefined

                        if not floorOnly do (
                            for o in geometry where o != p and not o.isHidden and not o.xray and not (matchPattern o.name pattern:"AI_*") do (
                                local h = intersectRay o viewRay
                                if h != undefined do (
                                    local d = distance viewRay.pos h.pos
                                    if d < bestDist do (
                                        bestDist = d
                                        hitPt = h.pos
                                    )
                                )
                            )
                        )

                        local finalPos = [0.0, 0.0, floorZ]
                        if hitPt != undefined then (
                            finalPos = hitPt
                        ) else if viewRay.dir.z != 0.0 then (
                            local t = (floorZ - viewRay.pos.z) / viewRay.dir.z
                            if t > 0.0 do finalPos = viewRay.pos + viewRay.dir * t
                        )

                        p.isHidden = false
                        p.pos = finalPos
                        redrawViews()
                        true
                    ) else (
                        if not p.isHidden do (
                            p.isHidden = true
                            redrawViews()
                        )
                        false
                    )
                )
            ) else false
        )
        """
        return bool(rt.execute(ms_code))
    except Exception:
        return False


def end_drag_preview():
    """Remove o nó fantasma temporário após o término ou cancelamento do drag."""
    if rt is None:
        return
    try:
        rt.execute(f"""
        (
            undo off (
                local p = getNodeByName "{DRAG_PREVIEW_NODE_NAME}"
                if p != undefined and isValidNode p do (
                    delete p
                    redrawViews()
                )
            )
        )
        """)
    except Exception:
        pass
