
from icrawler.builtin import BingImageCrawler
import os

plants = [
"Tulsi plant","Neem plant","Giloy plant","Ashwagandha plant","Turmeric plant",
"Ginger plant","Amla plant","Brahmi plant","Shatavari plant","Haritaki plant",
"Licorice plant","Triphala herb","Noni plant","Mint leaves","Aloe vera plant",
"Coriander leaves","Fenugreek leaves","Gurmar plant","Black pepper plant",
"Cinnamon plant","Vasaka plant","Shankhpushpi plant","Manjistha plant",
"Punarnava plant","Moringa plant","Bhringraj plant","Senna plant",
"Kalmegh plant","Safed musli plant","Cardamom plant"
]

dataset_path = os.path.join("dataset", "plants_dataset")
os.makedirs(dataset_path, exist_ok=True)

print("Downloading plant dataset...\n")

for plant in plants:

    folder = plant.split(" ")[0]
    save_path = os.path.join(dataset_path, folder)

    os.makedirs(save_path, exist_ok=True)

    print(f"Downloading {plant} images...")

    crawler = BingImageCrawler(storage={'root_dir': save_path})
    crawler.crawl(keyword=plant, max_num=80)

print("\nDataset download completed!")
