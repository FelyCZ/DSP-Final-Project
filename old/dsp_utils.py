# from dsp import AccelerationData, FFTData
# import matplotlib.pyplot as plt
#
# import numpy as np
#
# from matplotlib.patches import Ellipse
# import matplotlib.transforms as transforms
#
#
# def plot_resample_preview(orig: AccelerationData, res: AccelerationData, start: int = 0, length: int = 200) -> tuple[plt.Figure, plt.Axes]:
#     fig, ax = plt.subplots(4, figsize=(20, 8))
#     ratio = orig.size / res.size
#     r = length
#     s = start
#
#     ax[0].plot(orig.t[int(s * ratio):int((r + s) * ratio)], orig.x[int(s * ratio):int((r + s) * ratio)])
#     ax[0].plot(res.t[s:int((r + s))], res.x[s:int((r + s))], "ko")
#
#     ax[1].plot(orig.t[int(s * ratio):int((r + s) * ratio)], orig.y[int(s * ratio):int((r + s) * ratio)])
#     ax[1].plot(res.t[s:int((r + s))], res.y[s:int((r + s))], "ko")
#
#     ax[2].plot(orig.t[int(s * ratio):int((r + s) * ratio)], orig.z[int(s * ratio):int((r + s) * ratio)])
#     ax[2].plot(res.t[s:int((r + s))], res.z[s:int((r + s))], "ko")
#
#     ax[3].plot(orig.t[int(s * ratio):int((r + s) * ratio)], orig.absolute[int(s * ratio):int((r + s) * ratio)])
#     ax[3].plot(res.t[s:int((r + s))], res.absolute[s:int((r + s))], "ko")
#
#     return fig, ax
#
# def simple_xy_plot(x,y):
#     fig, ax = plt.subplots(1, figsize=(10, 5))
#     ax.plot(x,y)
#
# def simple_xy_scatterplot(x,y):
#     fig, ax = plt.subplots(1, figsize=(10, 5))
#     ax.scatter(x,y)
#
# # --- Helper Function for Confidence Ellipse (Required for the scatter plot) ---
# # noinspection SpellCheckingInspection
# def plot_confidence_ellipse(ax, x, y, n_std=1.0, edgecolor='black', **kwargs) -> Ellipse | None:
#     """
#     Plots an ellipse demonstrating the confidence interval (n_std) of the data (x, y).
#     This function calculates the covariance and uses it to draw the ellipse shape,
#     orientation, and size centered at the mean of the data.
#     """
#     if x.size < 2:
#         return None
#
#     # Calculate covariance and Pearson correlation coefficient
#     cov = np.cov(x, y)
#     pearson = cov[0, 1] / np.sqrt(cov[0, 0] * cov[1, 1])
#
#     # Calculate major and minor axes for the unit ellipse (pre-scaling/rotation)
#     ell_radius_x = np.sqrt(1 + pearson)
#     ell_radius_y = np.sqrt(1 - pearson)
#     ellipse = Ellipse((0, 0), width=ell_radius_x * 2, height=ell_radius_y * 2,
#                       edgecolor=edgecolor, facecolor='none', **kwargs)
#
#     # Scaling factors based on standard deviations and the desired n_std
#     scale_x = np.sqrt(cov[0, 0]) * n_std
#     scale_y = np.sqrt(cov[1, 1]) * n_std
#
#     mean_x = np.mean(x)
#     mean_y = np.mean(y)
#
#     # Transformation to rotate, scale, and translate the ellipse
#     transf = transforms.Affine2D() \
#         .rotate_deg(45) \
#         .scale(scale_x, scale_y) \
#         .translate(mean_x, mean_y)
#
#     ellipse.set_transform(transf + ax.transData)
#     return ax.add_patch(ellipse)
#
# def plot_final(fft_flat, fft_down, fft_up):
#     """
#     Generates the 4x3 figure layout with spectral plots (3x3) and a scatter plot
#     with confidence ellipses, based on the provided FFTData objects.
#
#     Args:
#         fft_flat (FFTData): Data object for 'Walking on the flat surface'.
#         fft_down (FFTData): Data object for 'Walking down'.
#         fft_up (FFTData): Data object for 'Walking up'.
#     """
#
#     fig = plt.figure(figsize=(14, 12))
#
#     # GridSpec Layout: 4 rows (3 small for spectra, 1 large for scatter) and 3 columns
#     gs = fig.add_gridspec(nrows=4, ncols=3,
#                           hspace=0.4, wspace=0.2,
#                           height_ratios=[1, 1, 1, 3.5])  # The last row is significantly taller
#
#     # Organize data for iteration over columns
#     all_conditions = [
#         {'data': fft_flat, 'color': 'red', 'title': '(a) FLAT SURFACE SPECTRA', 'label': 'Walking on the flat surface'},
#         {'data': fft_down, 'color': 'green', 'title': '(b) DOWN WALKING SPECTRA', 'label': 'Walking down'},
#         {'data': fft_up, 'color': 'blue', 'title': '(c) UP WALKING SPECTRA', 'label': 'Walking up'},
#     ]
#
#     # Directions for spectral plots (rows)
#     direction_keys = ['x', 'y', 'z']
#     directions_labels = ['Dir x', 'Dir y', 'Dir z']
#
#     # --- Plotting Spectra (a, b, c) ---
#     for col_idx, condition_info in enumerate(all_conditions):
#         condition_data = condition_info['data']
#         color = condition_info['color']
#
#         # Iterate over the three directions (rows)
#         for row_idx, (key, label) in enumerate(zip(direction_keys, directions_labels)):
#             ax = fig.add_subplot(gs[row_idx, col_idx])
#
#             # Retrieve the spectrum data dynamically from the FFTData object
#             spectrum = getattr(condition_data, key)
#
#             # Plot data
#             ax.plot(condition_data.freq, spectrum, label=label, color=color, linewidth=1)
#
#             # Aesthetics
#             ax.set_xlim(0, 20)
#             ax.set_ylim(0, 0.5)
#             ax.set_yticks([0, 0.5])
#             ax.tick_params(axis='both', which='major', labelsize=10)
#             ax.legend(loc='upper right', fontsize=8, frameon=True)
#
#             # Set X-label only for the bottom row of spectra plots
#             if row_idx == 2:
#                 ax.set_xlabel('Frequency [Hz]', fontsize=10)
#             else:
#                 ax.set_xticklabels([])
#
#             # Add the main column title only once
#             if row_idx == 0:
#                 ax.set_title(condition_info['title'], fontsize=12, fontweight='bold', pad=10)
#
#     # --- Plotting Scatter Distribution (d) ---
#
#     ax_scatter = fig.add_subplot(gs[3, :])  # Spans all 3 columns in the last row
#     ax_scatter.set_title('(d) DETAIL DISTRIBUTION OF PATTERNS FOR WINDOWS OF 120 SAMPLES', fontsize=12,
#                          fontweight='bold', pad=10)
#
#     # The list of standard deviations for the nested ellipses
#     n_stds = [3.0, 2.0, 1.0]
#
#     # Loop through clusters to plot data points and ellipses
#     for condition in all_conditions:
#         F1 = condition['data'].F1
#         F2 = condition['data'].F2
#         color = condition['color']
#         name = condition['label']
#
#         # Safety check: Ensure scatter data exists before plotting
#         if F1.size == 0 or F2.size == 0 or F1.size != F2.size:
#             print(f"Warning: No valid scatter data for {name}. Skipping.")
#             continue
#
#         # 1. Plot individual sample points (hollow circles)
#         ax_scatter.plot(F1, F2, 'o', markerfacecolor='none', markeredgecolor=color, markersize=6, alpha=0.8)
#
#         # 2. Plot the cluster center (filled circle)
#         ax_scatter.plot(np.mean(F1), np.mean(F2), 'o', markerfacecolor=color, markeredgecolor='black', markersize=8,
#                         zorder=5)
#
#         # 3. Plot nested confidence ellipses
#         for n_std in n_stds:
#             # Varying alpha for nested look
#             alpha = 0.5 if n_std == n_stds[0] else 0.2
#             plot_confidence_ellipse(ax_scatter, F1, F2, n_std=n_std, edgecolor=color, alpha=alpha, linestyle='-',
#                                     linewidth=1.5, zorder=1)
#
#     # --- Scatter Plot Aesthetics and Labels ---
#     ax_scatter.set_xlabel('F1: Direction x / Frequency <8,12> Hz', fontsize=10)
#     ax_scatter.set_ylabel('F2: Direction y / Frequency <8,12> Hz', fontsize=10)
#     # Set fixed limits based on the typical visual structure of the original image
#     ax_scatter.set_xlim(0.02, 0.35)
#     ax_scatter.set_ylim(0.0, 0.25)
#     ax_scatter.tick_params(axis='both', which='major', labelsize=10)
#     ax_scatter.grid(False)
#
#     # --- Custom Legend for Scatter Plot (Mimicking the open circle) ---
#     # We define custom handles to ensure the hollow circle appears correctly in the legend
#     legend_handles = [
#         plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='none', markeredgecolor='red', markersize=8),
#         plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='none', markeredgecolor='green', markersize=8),
#         plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='none', markeredgecolor='blue', markersize=8)
#     ]
#     legend_labels = [
#         'Walking on the flat surface',
#         'Walking down',
#         'Walking up'
#     ]
#
#     ax_scatter.legend(legend_handles, legend_labels, loc='upper right', frameon=True, fontsize=10,
#                       markerscale=1.5, handletextpad=0.5)
#
#     plt.tight_layout(rect=(0, 0, 1, 1))  # Adjust layout for a clean display
#     plt.show()