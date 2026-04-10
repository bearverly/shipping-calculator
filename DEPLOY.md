# Deploy to PythonAnywhere -- Step by Step

This guide will get the Shipping Calculator live on the internet at `yourusername.pythonanywhere.com` in about 10 minutes. No credit card required.

---

## Step 1: Create a PythonAnywhere Account

1. Go to **https://www.pythonanywhere.com/registration/register/beginner/**
2. Pick a **username** (this becomes your URL: `yourusername.pythonanywhere.com`)
3. Confirm your email

---

## Step 2: Upload the Project Files

### Option A: Upload via ZIP (easiest)

1. On your local machine, create a ZIP of the `shipping_calculator` folder
2. In PythonAnywhere, go to **Files** tab (top nav)
3. Click **Upload a file** and upload the ZIP
4. Open a **Bash console** (from the Consoles tab), then run:

```bash
cd ~
unzip shipping_calculator.zip
```

### Option B: Upload files individually

1. In PythonAnywhere, go to **Files** tab
2. Navigate to `/home/yourusername/`
3. Create a new directory called `shipping_calculator`
4. Upload each file/folder maintaining this structure:

```
/home/yourusername/shipping_calculator/
├── app.py
├── wsgi.py
├── requirements.txt
├── zipcode_lookup.py
├── carriers/
│   ├── __init__.py
│   ├── base.py
│   ├── dhl.py
│   ├── fedex.py
│   ├── ups.py
│   ├── usps.py
│   └── zones.py
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

### Option C: Clone from a Git repository

If you push the project to GitHub first, you can clone it directly:

```bash
cd ~
git clone https://github.com/yourusername/shipping_calculator.git
```

---

## Step 3: Create a Virtual Environment and Install Dependencies

Open a **Bash console** from the **Consoles** tab, then run these commands:

```bash
cd ~/shipping_calculator
mkvirtualenv --python=/usr/bin/python3.10 shipping-env
pip install -r requirements.txt
```

Note: If `mkvirtualenv` is not available, use:

```bash
python3.10 -m venv ~/shipping-env
source ~/shipping-env/bin/activate
pip install -r ~/shipping_calculator/requirements.txt
```

---

## Step 4: Configure the Web App

1. Go to the **Web** tab in PythonAnywhere
2. Click **Add a new web app**
3. Click **Next** (accept the free subdomain `yourusername.pythonanywhere.com`)
4. Select **Manual configuration** (NOT Flask -- we'll configure it ourselves)
5. Select **Python 3.10**
6. Click **Next** to create the app

---

## Step 5: Configure the WSGI File

On the **Web** tab, find the **Code** section. Click the link to the **WSGI configuration file** (it will look like `/var/www/yourusername_pythonanywhere_com_wsgi.py`).

**Delete everything in that file** and replace it with:

```python
import sys
import os

# Add your project directory to the path
project_dir = '/home/yourusername/shipping_calculator'
if project_dir not in sys.path:
    sys.path.insert(0, project_dir)

from app import app as application
```

**Important**: Replace `yourusername` with your actual PythonAnywhere username.

Click **Save**.

---

## Step 6: Set the Virtual Environment Path

On the **Web** tab, find the **Virtualenv** section.

Enter the path to your virtual environment:

```
/home/yourusername/.virtualenvs/shipping-env
```

Or if you used `python3.10 -m venv`:

```
/home/yourusername/shipping-env
```

---

## Step 7: Configure Static Files

On the **Web** tab, find the **Static files** section.

Add one entry:

| URL         | Directory                                          |
|-------------|----------------------------------------------------|
| `/static/`  | `/home/yourusername/shipping_calculator/static`     |

This lets PythonAnywhere serve CSS and JS files directly (faster than going through Flask).

---

## Step 8: Reload and Go Live

1. Scroll to the top of the **Web** tab
2. Click the green **Reload** button
3. Visit **https://yourusername.pythonanywhere.com**

Your shipping calculator is now live.

---

## Troubleshooting

### "Something went wrong" or error page

1. On the **Web** tab, click the **Error log** link
2. Check the most recent entries for Python errors
3. Common issues:
   - Wrong path in WSGI file (make sure the username is correct)
   - Virtual environment not set or packages not installed
   - Missing files (check the directory structure matches what's listed above)

### "Module not found" errors

Make sure the virtualenv path is set correctly on the Web tab, and that you ran `pip install -r requirements.txt` inside the virtualenv.

### Updating the app later

1. Upload/replace the changed files via the **Files** tab
2. Go to the **Web** tab and click **Reload**

---

## Summary

| Setting                  | Value                                                    |
|--------------------------|----------------------------------------------------------|
| Source code directory     | `/home/yourusername/shipping_calculator`                  |
| WSGI file                | `/var/www/yourusername_pythonanywhere_com_wsgi.py`        |
| Virtualenv               | `/home/yourusername/.virtualenvs/shipping-env`            |
| Static URL               | `/static/`                                               |
| Static directory          | `/home/yourusername/shipping_calculator/static`           |
| Python version           | 3.10                                                     |
| Live URL                 | `https://yourusername.pythonanywhere.com`                 |
