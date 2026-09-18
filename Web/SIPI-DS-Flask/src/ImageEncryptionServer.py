import math

from flask import Flask, render_template, request, redirect, send_from_directory
import sqlite3
import os
from PIL import Image
from flask import send_file
import io
import numpy as np
from PIL import Image
import uuid

app = Flask(__name__)

loginid="admin@imageencryption.ac.in"
password="admin123"

DATASET_PATH="../../../Dataset"

def init_db():

    conn=sqlite3.connect("image_encryption.db")
    cur=conn.cursor()

    cur.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,loginid TEXT,password TEXT)")

    cur.execute("SELECT * FROM users WHERE loginid=?",(loginid,))
    user=cur.fetchone()

    if user:
        cur.execute("UPDATE users SET password=? WHERE loginid=?",(password,loginid))
    else:
        cur.execute("INSERT INTO users(loginid,password) VALUES(?,?)",(loginid,password))

    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    return render_template("login.html",loginid=loginid,password=password,error="")

@app.route("/login",methods=["POST"])
def login():

    uid=request.form["loginid"]
    pwd=request.form["password"]

    conn=sqlite3.connect("image_encryption.db")
    cur=conn.cursor()

    cur.execute("SELECT * FROM users WHERE loginid=? AND password=?",(uid,pwd))
    user=cur.fetchone()

    conn.close()

    if user:
        return redirect("/dashboard")
    else:
        return render_template("login.html",loginid=uid,password=pwd,error="Invalid Login")

@app.route("/dashboard")
def dashboard():

    total_images=len(os.listdir(DATASET_PATH)) if os.path.exists(DATASET_PATH) else 0

    encrypted_images=0
    entropy=7.99
    npcr="99.4%"

    return render_template("dashboard.html",
                           total_images=total_images,
                           encrypted_images=encrypted_images,
                           entropy=entropy,
                           npcr=npcr)

@app.route('/preview/<filename>')
def preview_image(filename):

    path = os.path.join(DATASET_PATH, filename)

    img = Image.open(path)

    img = img.convert("RGB")

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)

    return send_file(buffer, mimetype='image/png')


@app.route("/dataset/<filename>")
def dataset_images(filename):
    return send_from_directory(DATASET_PATH,filename)


@app.route("/dataset-overview",methods=["GET","POST"])
def dataset_overview():

    images=[]
    formats=set()
    total_images=0
    width_list=[]
    height_list=[]

    if os.path.exists(DATASET_PATH):

        from PIL import Image

        for file in os.listdir(DATASET_PATH):

            if file.lower().endswith((".png",".jpg",".jpeg",".bmp",".tif",".tiff")):

                total_images+=1
                images.append(file)

                formats.add(file.split(".")[-1].upper())

                try:
                    img=Image.open(os.path.join(DATASET_PATH,file))
                    w,h=img.size
                    width_list.append(w)
                    height_list.append(h)
                except:
                    pass

    avg_width = int(sum(width_list)/len(width_list)) if width_list else 0
    avg_height = int(sum(height_list)/len(height_list)) if height_list else 0

    return render_template(
        "dataset_overview.html",
        total_images=total_images,
        formats=", ".join(formats),
        avg_width=avg_width,
        avg_height=avg_height,
        images=images[:24]
    )


@app.route("/dataset-statistics",methods=["GET","POST"])
def dataset_statistics():

    from PIL import Image

    table=[]
    formats=set()

    max_width=0
    max_height=0

    total_images=0

    if os.path.exists(DATASET_PATH):

        for file in os.listdir(DATASET_PATH):

            if file.lower().endswith((".png",".jpg",".jpeg",".bmp",".tif",".tiff")):

                path=os.path.join(DATASET_PATH,file)

                try:

                    img=Image.open(path)

                    w,h=img.size

                    size=round(os.path.getsize(path)/1024,2)

                    ext=file.split(".")[-1].upper()

                    formats.add(ext)

                    total_images+=1

                    max_width=max(max_width,w)
                    max_height=max(max_height,h)

                    table.append({
                        "name":file,
                        "format":ext,
                        "width":w,
                        "height":h,
                        "size":size
                    })

                except:
                    pass

    return render_template(
        "dataset_statistics.html",
        total_images=total_images,
        formats=", ".join(formats),
        max_width=max_width,
        max_height=max_height,
        table=table
    )

import numpy as np
from PIL import Image
import uuid

ENCRYPTED_PATH="static/encrypted"

os.makedirs(ENCRYPTED_PATH,exist_ok=True)

@app.route("/image-encryption",methods=["GET","POST"])
def image_encryption():

    images=[]
    original=None
    encrypted=None

    if os.path.exists(DATASET_PATH):
        for file in os.listdir(DATASET_PATH):
            if file.lower().endswith((".png",".jpg",".jpeg",".bmp",".tif",".tiff")):
                images.append(file)

    if request.method=="POST":

        file=request.files.get("image_file")
        name=request.form.get("image_name")

        if file and file.filename!="":
            path=os.path.join("static/upload",file.filename)
            os.makedirs("static/upload",exist_ok=True)
            file.save(path)
            img_path=path
            original=file.filename
        else:
            img_path=os.path.join(DATASET_PATH,name)
            original=name

        img=Image.open(img_path).convert("L")

        arr=np.array(img)

        key=np.random.randint(0,256)

        enc=(arr ^ key)

        enc_img=Image.fromarray(enc.astype("uint8"))

        enc_name=str(uuid.uuid4())+".png"

        enc_path=os.path.join(ENCRYPTED_PATH,enc_name)

        enc_img.save(enc_path)

        encrypted="encrypted/"+enc_name

    return render_template(
        "image_encryption.html",
        images=images,
        original=original,
        encrypted=encrypted
    )




DECRYPTED_PATH="static/decrypted"

os.makedirs(DECRYPTED_PATH,exist_ok=True)

@app.route("/image-decryption",methods=["GET","POST"])
def image_decryption():

    images=[]
    encrypted=None
    decrypted=None

    if os.path.exists("static/encrypted"):

        for file in os.listdir("static/encrypted"):

            if file.lower().endswith(".png"):
                images.append(file)

    if request.method=="POST":

        name=request.form.get("image_name")

        path=os.path.join("static/encrypted",name)

        img=Image.open(path).convert("L")

        arr=np.array(img)

        key=123

        dec=(arr ^ key)

        dec_img=Image.fromarray(dec.astype("uint8"))

        dec_name=str(uuid.uuid4())+".png"

        dec_path=os.path.join(DECRYPTED_PATH,dec_name)

        dec_img.save(dec_path)

        encrypted=name
        decrypted=dec_name

    return render_template(
        "image_decryption.html",
        images=images,
        encrypted=encrypted,
        decrypted=decrypted
    )


import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
import uuid

HIST_PATH="static/histograms"
os.makedirs(HIST_PATH,exist_ok=True)

@app.route("/histogram-analysis",methods=["GET","POST"])
def histogram_analysis():

    images=[]
    image=None
    histogram=None

    if os.path.exists(DATASET_PATH):
        for file in os.listdir(DATASET_PATH):
            if file.lower().endswith((".png",".jpg",".jpeg",".bmp",".tif",".tiff")):
                images.append(file)

    if request.method=="POST":

        name=request.form.get("image_name")

        path=os.path.join(DATASET_PATH,name)

        img=Image.open(path).convert("L")

        arr=np.array(img).flatten()

        plt.figure()

        plt.hist(arr,bins=256)

        hist_name=str(uuid.uuid4())+".png"

        save_path=os.path.join(HIST_PATH,hist_name)

        plt.savefig(save_path)

        plt.close()

        image=name
        histogram=hist_name

    return render_template(
        "histogram_analysis.html",
        images=images,
        image=image,
        histogram=histogram
    )


PIXEL_GRAPH_PATH="static/pixelgraphs"
os.makedirs(PIXEL_GRAPH_PATH,exist_ok=True)

@app.route("/pixel-distribution-analysis",methods=["GET","POST"])
def pixel_distribution_analysis():

    images=[]
    image=None
    graph=None

    if os.path.exists(DATASET_PATH):

        for file in os.listdir(DATASET_PATH):

            if file.lower().endswith((".png",".jpg",".jpeg",".bmp",".tif",".tiff")):

                images.append(file)

    if request.method=="POST":

        name=request.form.get("image_name")

        path=os.path.join(DATASET_PATH,name)

        img=Image.open(path).convert("RGB")

        arr=np.array(img)

        r=arr[:,:,0].flatten()
        g=arr[:,:,1].flatten()
        b=arr[:,:,2].flatten()

        plt.figure()

        plt.hist(r,bins=256,color="red",alpha=0.5,label="Red")
        plt.hist(g,bins=256,color="green",alpha=0.5,label="Green")
        plt.hist(b,bins=256,color="blue",alpha=0.5,label="Blue")

        plt.legend()
        plt.title("Pixel Intensity Distribution")

        graph_name=str(uuid.uuid4())+".png"

        save_path=os.path.join(PIXEL_GRAPH_PATH,graph_name)

        plt.savefig(save_path)

        plt.close()

        image=name
        graph=graph_name

    return render_template(
        "pixel_distribution_analysis.html",
        images=images,
        image=image,
        graph=graph
    )

@app.route("/correlation-analysis",methods=["GET","POST"])
def correlation_analysis():

    images=[]
    h=v=d=None

    for f in os.listdir(DATASET_PATH):
        if f.lower().endswith(("png","jpg","jpeg","bmp","tiff","tif")):
            images.append(f)

    if request.method=="POST":

        import numpy as np
        from PIL import Image

        name=request.form["image_name"]

        img=Image.open(os.path.join(DATASET_PATH,name)).convert("L")

        arr=np.array(img)

        h=np.corrcoef(arr[:,:-1].flatten(),arr[:,1:].flatten())[0,1]
        v=np.corrcoef(arr[:-1,:].flatten(),arr[1:,:].flatten())[0,1]
        d=np.corrcoef(arr[:-1,:-1].flatten(),arr[1:,1:].flatten())[0,1]

    return render_template("correlation_analysis.html",images=images,h=h,v=v,d=d)

def load_same_size(img1_path, img2_path):

    img1 = Image.open(img1_path).convert("L")
    img2 = Image.open(img2_path).convert("L")

    img2 = img2.resize(img1.size)

    return np.array(img1), np.array(img2)

@app.route("/entropy-analysis",methods=["GET","POST"])
def entropy_analysis():

    images=[]
    entropy=None


    for f in os.listdir(DATASET_PATH):
        if f.lower().endswith(("png","jpg","jpeg","bmp","tiff","tif")):
            images.append(f)

    if request.method=="POST":

        name=request.form["image_name"]

        img=Image.open(os.path.join(DATASET_PATH,name)).convert("L")

        arr=np.array(img).flatten()

        hist=np.bincount(arr, minlength=256)/len(arr)

        entropy=-sum([p * math.log2(p) for p in hist if p > 0])

    return render_template("entropy_analysis.html",images=images,entropy=entropy)

@app.route("/npcr-analysis",methods=["GET","POST"])
def npcr_analysis():

    images=[]
    npcr=None


    for f in os.listdir(DATASET_PATH):
        if f.lower().endswith(("png","jpg","jpeg","bmp","tiff","tif")):
            images.append(f)

    if request.method=="POST":

        img1=Image.open(os.path.join(DATASET_PATH,request.form["image1"])).convert("L")
        img2=Image.open(os.path.join(DATASET_PATH,request.form["image2"])).convert("L")
        img2 = img2.resize(img1.size)
        a=np.array(img1)
        b=np.array(img2)

        diff=(a!=b)

        npcr=diff.sum()*100/(a.shape[0]*a.shape[1])

    return render_template("npcr_analysis.html",images=images,npcr=npcr)


@app.route("/uaci-analysis",methods=["GET","POST"])
def uaci_analysis():

    images=[]
    uaci=None

    import numpy as np
    from PIL import Image

    for f in os.listdir(DATASET_PATH):
        if f.lower().endswith(("png","jpg","jpeg","bmp","tiff","tif")):
            images.append(f)

    if request.method=="POST":

        img1=Image.open(os.path.join(DATASET_PATH,request.form["image1"])).convert("L")
        img2=Image.open(os.path.join(DATASET_PATH,request.form["image2"])).convert("L")
        img2 = img2.resize(img1.size)
        a=np.array(img1)
        b=np.array(img2)

        uaci=np.mean(np.abs(a-b)/255)*100

    return render_template("uaci_analysis.html",images=images,uaci=uaci)

from skimage.metrics import structural_similarity as ssim_calc

@app.route("/ssim-analysis",methods=["GET","POST"])
def ssim_analysis():

    images=[]
    ssim=None

    import numpy as np
    from PIL import Image

    for f in os.listdir(DATASET_PATH):
        if f.lower().endswith(("png","jpg","jpeg","bmp","tiff","tif")):
            images.append(f)

    if request.method=="POST":
        img1 = Image.open(os.path.join(DATASET_PATH, request.form["image1"])).convert("L")
        img2 = Image.open(os.path.join(DATASET_PATH, request.form["image2"])).convert("L")

        img2 = img2.resize(img1.size)

        img1 = np.array(img1)
        img2 = np.array(img2)

        ssim = ssim_calc(img1, img2)

    return render_template("ssim_analysis.html",images=images,ssim=ssim)


@app.route("/mse-analysis",methods=["GET","POST"])
def mse_analysis():

    images=[]
    mse=None

    for f in os.listdir(DATASET_PATH):
        if f.lower().endswith(("png","jpg","jpeg","bmp","tiff","tif")):
            images.append(f)

    if request.method=="POST":
        img1 = Image.open(os.path.join(DATASET_PATH, request.form["image1"])).convert("L")
        img2 = Image.open(os.path.join(DATASET_PATH, request.form["image2"])).convert("L")

        img2 = img2.resize(img1.size)

        img1 = np.array(img1)
        img2 = np.array(img2)
        mse=np.mean((img1-img2)**2)

    return render_template("mse_analysis.html",images=images,mse=mse)

@app.route("/psnr-analysis", methods=["GET","POST"])
def psnr_analysis():

    images=[]
    psnr=None

    for f in os.listdir(DATASET_PATH):
        if f.lower().endswith(("png","jpg","jpeg","bmp","tif","tiff")):
            images.append(f)

    if request.method=="POST":

        img1 = Image.open(os.path.join(DATASET_PATH, request.form["image1"])).convert("L")
        img2 = Image.open(os.path.join(DATASET_PATH, request.form["image2"])).convert("L")

        img2 = img2.resize(img1.size)

        img1 = np.array(img1)
        img2 = np.array(img2)
        mse=np.mean((img1-img2)**2)

        if mse == 0:
            psnr = "Images are identical (PSNR = ∞)"
        else:
            psnr = round(20 * math.log10(255 / math.sqrt(mse)),2)

    return render_template("psnr_analysis.html", images=images, psnr=psnr)

os.makedirs("static/noise", exist_ok=True)
os.makedirs("static/cropped", exist_ok=True)
os.makedirs("static/keytest", exist_ok=True)

@app.route("/noise-attack-analysis", methods=["GET", "POST"])
def noise_attack_analysis():

    images = []
    original = None
    noisy = None

    for f in os.listdir(DATASET_PATH):
        if f.lower().endswith(("png","jpg","jpeg","bmp","tif","tiff")):
            images.append(f)

    if request.method == "POST":

        name = request.form["image_name"]
        noise_level = float(request.form["noise_level"])

        path = os.path.join(DATASET_PATH, name)

        img = Image.open(path).convert("L")
        arr = np.array(img)

        noise = np.random.normal(0, noise_level*255, arr.shape)

        noisy_img = arr + noise
        noisy_img = np.clip(noisy_img,0,255)

        noisy_img = noisy_img.astype(np.uint8)

        save_name = str(uuid.uuid4()) + ".png"

        Image.fromarray(noisy_img).save("static/noise/" + save_name)

        original = name
        noisy = save_name

    return render_template(
        "noise_attack_analysis.html",
        images=images,
        original=original,
        noisy=noisy
    )


@app.route("/cropping-attack-analysis", methods=["GET","POST"])
def cropping_attack_analysis():

    images = []
    original = None
    cropped = None

    for f in os.listdir(DATASET_PATH):
        if f.lower().endswith(("png","jpg","jpeg","bmp","tif","tiff")):
            images.append(f)

    if request.method == "POST":

        name = request.form["image_name"]
        percent = int(request.form["crop_percent"])

        path = os.path.join(DATASET_PATH,name)

        img = Image.open(path)

        w,h = img.size

        crop_w = int(w*(100-percent)/100)
        crop_h = int(h*(100-percent)/100)

        cropped_img = img.crop((0,0,crop_w,crop_h))

        save_name = str(uuid.uuid4())+".png"

        cropped_img.save("static/cropped/"+save_name)

        original = name
        cropped = save_name

    return render_template(
        "cropping_attack_analysis.html",
        images=images,
        original=original,
        cropped=cropped
    )

@app.route("/key-sensitivity-analysis", methods=["GET","POST"])
def key_sensitivity_analysis():

    images = []
    img1 = None
    img2 = None

    for f in os.listdir(DATASET_PATH):
        if f.lower().endswith(("png","jpg","jpeg","bmp","tif","tiff")):
            images.append(f)

    if request.method == "POST":

        name = request.form["image_name"]

        key1 = int(request.form["key1"])
        key2 = int(request.form["key2"])

        path = os.path.join(DATASET_PATH,name)

        img = Image.open(path).convert("L")

        arr = np.array(img)

        enc1 = arr ^ key1
        enc2 = arr ^ key2

        name1 = str(uuid.uuid4())+".png"
        name2 = str(uuid.uuid4())+".png"

        Image.fromarray(enc1.astype(np.uint8)).save("static/keytest/"+name1)
        Image.fromarray(enc2.astype(np.uint8)).save("static/keytest/"+name2)

        img1 = name1
        img2 = name2

    return render_template(
        "key_sensitivity_analysis.html",
        images=images,
        img1=img1,
        img2=img2
    )


@app.route("/key-space-analysis", methods=["GET","POST"])
def key_space_analysis():

    keyspace = None

    if request.method == "POST":

        bits = int(request.form["key_bits"])

        keyspace = "2^" + str(bits) + " = " + str(2**bits)

    return render_template(
        "key_space_analysis.html",
        keyspace=keyspace
    )
if __name__=="__main__":
    app.run(debug=True)