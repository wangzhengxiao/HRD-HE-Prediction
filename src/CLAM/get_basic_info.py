import os
import openslide
import pandas as pd
import subprocess

svs = ""
def extract_slide_info(svs_file):
    """
    get key infomation: magnificance, MPP, level_downsamples, tile_width, tile_height
    """
    try:
        slide = openslide.OpenSlide(svs_file)

        objective_power = slide.properties.get('openslide.objective-power')

        mpp_x = slide.properties.get('openslide.mpp-x')
        mpp_y = slide.properties.get('openslide.mpp-y')

        level_downsamples = [slide.level_downsamples[i] for i in range(slide.level_count)]
        level_dimensions = [slide.level_dimensions[i] for i in range(slide.level_count)]

        tile_width = slide.properties.get("openslide.level[0].tile-width")
        tile_height = slide.properties.get("openslide.level[0].tile-height")

        return {
            "objective_power": objective_power,
            "mpp_x": float(mpp_x) if mpp_x else None,
            "mpp_y": float(mpp_y) if mpp_y else None,
            "level_downsamples": level_downsamples,
            "level_dimensions": level_dimensions,
            "Tile width": tile_width,
            "Tile height": tile_height
            }
    except Exception as e:
        print(f"Error processing file {svs_file}: {e}")
        return None
slide_basic_info = extract_slide_info(svs)
print(slide_basic_info)
