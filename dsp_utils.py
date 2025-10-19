from dsp import AccelerationData
import matplotlib.pyplot as plt


def plot_resample_preview(orig: AccelerationData, res: AccelerationData, start: int = 0, length: int = 200) -> tuple[plt.Figure, plt.Axes]:
    fig, ax = plt.subplots(4, figsize=(20, 8))
    ratio = orig.size / res.size
    r = length
    s = start

    ax[0].plot(orig.t[int(s * ratio):int((r + s) * ratio)], orig.x[int(s * ratio):int((r + s) * ratio)])
    ax[0].plot(res.t[s:int((r + s))], res.x[s:int((r + s))], "ko")

    ax[1].plot(orig.t[int(s * ratio):int((r + s) * ratio)], orig.y[int(s * ratio):int((r + s) * ratio)])
    ax[1].plot(res.t[s:int((r + s))], res.y[s:int((r + s))], "ko")

    ax[2].plot(orig.t[int(s * ratio):int((r + s) * ratio)], orig.z[int(s * ratio):int((r + s) * ratio)])
    ax[2].plot(res.t[s:int((r + s))], res.z[s:int((r + s))], "ko")

    ax[3].plot(orig.t[int(s * ratio):int((r + s) * ratio)], orig.absolute[int(s * ratio):int((r + s) * ratio)])
    ax[3].plot(res.t[s:int((r + s))], res.absolute[s:int((r + s))], "ko")

    return fig, ax
