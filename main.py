import discord
#from pass_gen import gen_pass
from discord.ext import commands
from keras.models import load_model
from PIL import Image, ImageOps
import random
import tensorflow
import numpy as np
import keras
import requests


description = """An example bot to showcase the discord.ext.commands extension
module.

There are a number of utility commands being showcased here."""

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

def get_class(model_path, labels_path, image_path):
    model = load_model(model_path, compile=False)
    class_names = open(labels_path, "r").readlines()

    data = np.ndarray(shape=(1, 224, 224, 3), dtype=np.float32)

    image = Image.open(image_path).convert("RGB")
    image = ImageOps.fit(image, (224, 224), Image.Resampling.LANCZOS)

    image_array = np.asarray(image)
    normalized_image_array = (image_array.astype(np.float32) / 127.5) - 1

    data[0] = normalized_image_array

    prediction = model.predict(data)
    index = np.argmax(prediction)
    class_name = class_names[index]
    confidence = prediction[0][index]

    return f"{class_name.strip()} ({confidence:.2f})"


bot = commands.Bot(command_prefix='?', description=description, intents=intents)


@bot.event
async def on_ready():
    # Tell the type checker that User is filled up at this point
    assert bot.user is not None

    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')

@bot.command()
async def obraz(ctx, nazwa):
    await ctx.send(file=discord.File(f"./{nazwa}.jpg"))


@bot.command()
async def zapisz_obraz(ctx):
    if ctx.message.attachments:
        attachment = ctx.message.attachments[0]

        await ctx.send(f"Nazwa: {attachment.filename}")
        await ctx.send(f"Link: {attachment.url}")
        await ctx.send(f"Rozmiar: {attachment.size} bajtów")
        file_name = attachment.filename
        file_url = attachment.url
        await attachment.save(f"./{attachment.filename}")
        await ctx.send(f"Zapisano obraz w ./{attachment.filename}")
    else:
        await ctx.send("Zapomniałeś załadować obraz :(")

@bot.command()
async def check(ctx):
    if ctx.message.attachments:
        for attachment in ctx.message.attachments:
            file_name = attachment.filename
            file_url = attachment.url
            await attachment.save(f"./{attachment.filename}")
            await ctx.send(get_class(model_path="./keras_model.h5", labels_path="labels.txt", image_path=f"./{attachment.filename}"))
    else:
        await ctx.send("Zapomniałeś załadować obraz :(")

bot.run("tokenik")
