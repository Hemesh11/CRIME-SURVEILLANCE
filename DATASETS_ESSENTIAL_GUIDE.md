# 📥 Dataset Download Guide - ESSENTIAL ONLY

## Quick Start (Recommended)

For **quick testing and development**, you only need **~7GB** of essential datasets instead of the full 150GB+.

## 1️⃣ Download Script Options

Run the dataset downloader:

```bash
python datasets/download_datasets.py
```

You'll see 3 options:
- **Option 1: ESSENTIAL ONLY (~7GB)** ⭐ **RECOMMENDED**
- Option 2: FULL DATASETS (~150GB+)
- Option 3: MODELS ONLY (~30MB)

**Choose Option 1** by pressing `1` and Enter.

---

## 2️⃣ What Gets Downloaded Automatically

The script will **automatically download**:
- ✅ YOLOv8 nano model (6MB) - Object detection
- ✅ YOLOv8 small model (22MB) - Better accuracy

---

## 3️⃣ Manual Downloads Required

### A. Weapon Detection Dataset (~2GB)

**Purpose:** Detect guns, knives, rifles in video feeds

**Option 1 - Roboflow (Easiest):**
1. Visit: https://universe.roboflow.com/weapon-detection
2. Click "Download Dataset"
3. Choose format: **YOLO v8**
4. Download ZIP file
5. Extract to: `c:\Users\hemes\Desktop\dosc\datasets\weapons\`

**Option 2 - Kaggle:**
```bash
# Install Kaggle CLI first
pip install kaggle

# Download dataset
kaggle datasets download -d weapondetectiondataset

# Extract to datasets/weapons/
```

**Folder structure should be:**
```
datasets/weapons/
├── images/
│   ├── train/
│   └── val/
└── labels/
    ├── train/
    └── val/
```

### B. Violence Detection Dataset (~5GB)

**Purpose:** Detect fights, abuse, assault behaviors

**Recommended: CCTV-Fights Dataset**
1. Visit: https://github.com/sedjro2002/CCTV-Fight-Detection
2. Follow their download instructions
3. Extract to: `c:\Users\hemes\Desktop\dosc\datasets\violence\`

**Alternative - Kaggle:**
```bash
kaggle datasets download -d mohamedmustafa/real-life-violence-situations-dataset

# Extract to datasets/violence/
```

**Folder structure should be:**
```
datasets/violence/
├── fights/
│   ├── video1.mp4
│   ├── video2.mp4
│   └── ...
└── non_fights/
    ├── video1.mp4
    └── ...
```

---

## 4️⃣ What We're SKIPPING (Not Essential)

These are **optional** for advanced training later:

❌ **UCF-Crime Dataset (128GB)** - Too large for initial testing  
❌ **VIRAT Dataset (200GB)** - Not needed for basic functionality  
❌ **COCO Dataset (25GB)** - YOLOv8 already pre-trained on COCO  

You can download these later if needed for production training.

---

## 5️⃣ Verify Your Setup

After downloading, check your structure:

```
datasets/
├── weapons/          ← You downloaded this (~2GB)
│   ├── images/
│   └── labels/
├── violence/         ← You downloaded this (~5GB)
│   ├── fights/
│   └── non_fights/
├── sample_videos/    ← Created by script
└── DATASETS.md       ← Created by script
```

---

## 6️⃣ Quick Kaggle Setup (Optional)

If using Kaggle datasets:

1. **Create Kaggle account**: https://www.kaggle.com/
2. **Get API token**:
   - Go to Account → API → "Create New API Token"
   - Download `kaggle.json`
3. **Place token**:
   - Windows: `C:\Users\<YourName>\.kaggle\kaggle.json`
   - Linux/Mac: `~/.kaggle/kaggle.json`
4. **Install Kaggle CLI**:
   ```bash
   pip install kaggle
   ```

---

## 7️⃣ Testing Without Datasets (Demo Mode)

**Good news:** You can test the system WITHOUT downloading datasets!

```bash
# Run in demo mode (uses webcam only, no training data needed)
python main.py --mode demo
```

Demo mode will:
- ✅ Use pre-trained YOLOv8 (auto-downloaded)
- ✅ Detect common objects (person, car, etc.)
- ✅ Show camera feed with detections
- ❌ Won't detect weapons/violence (needs training datasets)

---

## 8️⃣ Storage Requirements Summary

| What | Size | Required? |
|------|------|-----------|
| YOLOv8 Models | 30MB | ✅ Auto-downloaded |
| Weapon Detection | 2GB | ⭐ Recommended |
| Violence Detection | 5GB | ⭐ Recommended |
| **Total Essential** | **~7GB** | **For full features** |
| UCF-Crime | 128GB | ❌ Optional |
| VIRAT | 200GB | ❌ Optional |
| COCO | 25GB | ❌ Not needed |

---

## 9️⃣ Next Steps After Download

Once datasets are downloaded:

1. **Verify setup:**
   ```bash
   python datasets/download_datasets.py
   ```
   Choose option 1 to see instructions again.

2. **Configure system:**
   ```bash
   # Edit config file
   notepad config/config.yaml
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Test the system:**
   ```bash
   # Demo mode (no datasets needed)
   python main.py --mode demo
   
   # Production mode (with datasets)
   python main.py --mode production
   ```

5. **Launch web dashboard:**
   ```bash
   python src/web/app.py
   ```
   Open: http://localhost:5000

---

## 🆘 Troubleshooting

### "Script asks for choice but nothing happens"
**Solution:** Just press `1` and then Enter

### "Download links not working"
**Solution:** Links may change over time. Search:
- "weapon detection dataset YOLO"
- "CCTV fights dataset github"
- "violence detection dataset kaggle"

### "Not enough disk space"
**Solution:** 
- Free up at least 10GB
- Use external drive for datasets
- Skip violence dataset initially (weapons only = 2GB)

### "Kaggle command not found"
**Solution:**
```bash
pip install kaggle
# Then follow Kaggle setup steps above
```

---

## ✅ Summary Checklist

- [ ] Run `python datasets/download_datasets.py`
- [ ] Choose Option 1 (Essential Only)
- [ ] Download Weapon Detection dataset (2GB)
- [ ] Download Violence Detection dataset (5GB)
- [ ] Verify folder structure
- [ ] Test in demo mode: `python main.py --mode demo`
- [ ] Ready to go! 🎉

---

**💡 Pro Tip:** Start with demo mode (no datasets) to test if everything works, then download datasets for full features!

**🎯 You're now ready to run the surveillance system with essential datasets only!**
