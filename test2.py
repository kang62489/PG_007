import os
import numpy as np
import imageio.v3 as imageio
from rich import print
from scipy.ndimage import convolve1d
from pybaselines.whittaker import asls

def bin_2d_array(array, bin_size):
    shape = (array.shape[0] // bin_size, bin_size, array.shape[1] // bin_size, bin_size)
    binned_array = array.reshape(shape).mean(axis=(1, 3))
    return binned_array


# Load image
filename = '20241219-0010'
image = imageio.imread(f"{filename}.tif")


total_length = image.shape[0]

bin_size = 16
binned = np.zeros((image.shape[0], int(image.shape[1]/bin_size), int(image.shape[2]/bin_size)))

for i in range(total_length):
    binned[i] = bin_2d_array(image[i], bin_size)
print("Binning done")


frame_1 = binned[0]


bg_corr = np.zeros_like(binned)

for i in range(total_length):
    bg_corr[i] = binned[i] - frame_1
print("Background correction done")

        
# Apply moving average along axis=0
window_size = 5  # Define the window size for the moving average
kernel = np.ones(window_size) / window_size


sm = convolve1d(bg_corr, kernel, axis=0, mode='reflect')
print("Smoothing done")


timeseries = sm.reshape(sm.shape[0], -1).T
frames = timeseries.shape[0]
xdata = np.arange(frames)/20

trend_rm = np.zeros_like(timeseries)
for idx, ydata in enumerate(timeseries):
    baseline = asls(ydata, 1e6, 0.01, 3)
    ydata_corr = ydata - baseline[0]
    trend_rm[idx] = ydata_corr
    print("Processed frame: ", idx)
    
    
vmin = np.min(trend_rm)
vmax = np.max(trend_rm)
normalized = (trend_rm - vmin) / (vmax - vmin) * 255
normalized = normalized.astype(np.uint8).T.reshape(sm.shape)

    



output_foldername = 'output'
basedir = os.path.dirname(__file__)
dir_output = os.path.join(basedir, output_foldername)

if not os.path.exists(dir_output):
    os.mkdir(dir_output)

imageio.imwrite(os.path.join(dir_output, f'{filename}_final.tif'), normalized)
