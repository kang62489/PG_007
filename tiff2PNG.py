from PIL import Image, ImageSequence
#open tiff image 
im = Image.open("merged_S1_P0_3.tif")
#navigate to the folder were the layers are going to be saved 


#loop over layers and export jpeg instances
for i, page in enumerate(ImageSequence.Iterator(im)):
    page.mode = 'I'
    page.point(lambda i:i*(1./256)).convert('L').save(str(i)+'.png')