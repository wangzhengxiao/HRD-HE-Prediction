set -euo pipefail

PIP_INDEX_URL="${PIP_INDEX_URL:-https://pypi.org/simple}"

python -m pip install -i "$PIP_INDEX_URL" timm==0.9.8
python -m pip install -i "$PIP_INDEX_URL" torch
python -m pip install -i "$PIP_INDEX_URL" torchvision
python -m pip install -i "$PIP_INDEX_URL" h5py
python -m pip install -i "$PIP_INDEX_URL" pandas
python -m pip install -i "$PIP_INDEX_URL" PyYAML
python -m pip install -i "$PIP_INDEX_URL" opencv-python
python -m pip install -i "$PIP_INDEX_URL" matplotlib
python -m pip install -i "$PIP_INDEX_URL" scikit-learn
python -m pip install -i "$PIP_INDEX_URL" scipy
python -m pip install -i "$PIP_INDEX_URL" tqdm
python -m pip install -i "$PIP_INDEX_URL" openslide-python
python -m pip install -i "$PIP_INDEX_URL" tensorboardX
