# Feature definitions

This file lists the 72 temporal and 14 snapshot features used in the paper. Features are computed per utterance clip. To apply them to your own data, extract the signals below and derive the event thresholds from your own data as described in Section 2.

## 1. Signals

| Modality | Tool | Per-frame signal |
|---|---|---|
| Gaze | L2CS-Net (ResNet50) | Yaw and pitch |
| Gesture | MediaPipe Holistic | 3D landmarks of the right hand (RH), left hand (LH) and shoulder centre (SC), from which velocities are computed |
| Speech | Silero VAD, combined with utterance timestamps | Speech onset, offset and silences |

Relative timing features (`*_rel`) give the position of an event within the utterance clip, from 0 (start) to 1 (end).

## 2. Events

Event thresholds are derived from the empirical distribution of frame-to-frame values across the full dataset, rather than set to fixed values.

| Event | Definition | Threshold |
|---|---|---|
| Saccade | Frame where the change in yaw or pitch exceeds its threshold | 90th percentile of frame-to-frame yaw / pitch change |
| Fixation | Run of at least three consecutive frames with gaze change below the threshold | Median of frame-to-frame gaze change |
| Gesture burst (RH, LH, SC) | Frame where the velocity of that body part exceeds its threshold | 90th percentile of that body part's velocity |
| Gaze–gesture co-occurrence | Gaze and gesture events within ±3 frames of each other | Fixed window (≈125 ms at 23.98 fps) |
| Gaze–gesture cross-correlation | Sliding-window cross-correlation between gaze and gesture signals | Lags up to ±20 frames |

## 3. Temporal features (72)

### Dialogue (2)

| Feature | Definition |
|---|---|
| `dial_position` | Relative position of the utterance within its dialogue (larger = later) |
| `is_turn_change` | Whether the speaker differs from the previous utterance (0/1) |

### Gaze: Frequency (6)

| Feature | Definition |
|---|---|
| `n_saccades` | Number of saccades |
| `saccade_rate` | Saccades per frame |
| `n_fixations` | Number of fixations |
| `fix_rate` | Fixations per frame |
| `fix_coverage` | Proportion of the utterance spent in fixations |
| `mean_fix_duration` | Mean fixation duration |

### Gaze: Order / Timing (8)

| Feature | Definition |
|---|---|
| `first_saccade_rel`, `last_saccade_rel` | Relative time of the first / last saccade |
| `saccade_front_ratio` | Share of saccades in the first half of the utterance |
| `first_fix_rel`, `last_fix_rel` | Relative time of the first / last fixation |
| `fix_front_ratio` | Share of fixations in the first half of the utterance |
| `peak_yaw_rel`, `peak_pitch_rel` | Relative time of the largest yaw / pitch change |

### Gaze: Trajectory (10)

| Feature | Definition |
|---|---|
| `yaw_slope`, `pitch_slope` | Trend of yaw / pitch over the utterance |
| `yaw_early_mean`, `yaw_mid_mean`, `yaw_late_mean` | Mean yaw in the early, middle and late part of the utterance |
| `pitch_early_mean`, `pitch_mid_mean`, `pitch_late_mean` | Mean pitch in the early, middle and late part of the utterance |
| `gaze_entropy_yaw`, `gaze_entropy_pitch` | Entropy-based dispersion of yaw / pitch (higher = more dispersed) |

### Gesture: Frequency (3)

| Feature | Definition |
|---|---|
| `n_rh_bursts`, `n_lh_bursts`, `n_sc_bursts` | Number of bursts of the right hand, left hand and shoulder centre |

### Gesture: Order / Timing (12)

| Feature | Definition |
|---|---|
| `rh_burst_front_ratio`, `lh_burst_front_ratio`, `sc_burst_front_ratio` | Share of bursts in the first half of the utterance |
| `first_rh_burst_rel`, `first_lh_burst_rel`, `first_sc_burst_rel` | Relative time of the first burst |
| `last_rh_burst_rel`, `last_lh_burst_rel`, `last_sc_burst_rel` | Relative time of the last burst |
| `rh_peak_rel`, `lh_peak_rel`, `sc_peak_rel` | Relative time of peak velocity |

### Gesture: Velocity (8)

| Feature | Definition |
|---|---|
| `rh_jerk`, `lh_jerk`, `sc_jerk` | Jerk (abruptness) of movement |
| `rh_slope`, `lh_slope`, `sc_slope` | Trend of velocity over the utterance |
| `mean_rh_acc`, `max_rh_acc` | Mean / maximum right-hand acceleration |

### Gesture: Trajectory (9)

| Feature | Definition |
|---|---|
| `rh_early_mean`, `rh_mid_mean`, `rh_late_mean` | Mean right-hand velocity in the early, middle and late part of the utterance |
| `lh_early_mean`, `lh_mid_mean`, `lh_late_mean` | Mean left-hand velocity in the early, middle and late part of the utterance |
| `sc_early_mean`, `sc_mid_mean`, `sc_late_mean` | Mean shoulder-centre velocity in the early, middle and late part of the utterance |

### Speech: Duration (4)

| Feature | Definition |
|---|---|
| `_duration` | Utterance duration (s) |
| `speech_ratio` | Proportion of the utterance with detected speech |
| `inter_gap` | Gap between the previous utterance and this one |
| `longest_intra_pause` | Longest pause between speech segments |

### Speech: Timing (4)

| Feature | Definition |
|---|---|
| `pre_speech_silence` | Silence before the first speech onset (s) |
| `post_speech_silence` | Silence after the last speech offset |
| `speech_onset_rel` | Relative time of the first speech onset |
| `speech_offset_rel` | Relative time of the last speech offset |

### Speech: Structure (1)

| Feature | Definition |
|---|---|
| `n_speech_segments` | Number of speech segments |

### Cross-modal: Coordination (5)

| Feature | Definition |
|---|---|
| `xcorr_peak_lag` | Lag (frames) of the peak gaze–gesture cross-correlation |
| `xcorr_peak_corr` | Peak gaze–gesture cross-correlation |
| `xcorr_zero_lag` | Gaze–gesture cross-correlation at zero lag |
| `cooccurrence_rate` | Rate of gaze–gesture co-occurrence |
| `saccade_to_burst_gap_median` | Median delay from a saccade to the next gesture burst |

## 4. Snapshot features (14)

Aggregates over the whole utterance, without temporal structure.

| Feature | Definition |
|---|---|
| `gaze_mean_yaw`, `gaze_mean_pitch` | Mean yaw / pitch |
| `gaze_std_yaw`, `gaze_std_pitch` | Standard deviation of yaw / pitch |
| `gaze_max_d_yaw`, `gaze_max_d_pitch` | Maximum frame-to-frame yaw / pitch change |
| `gaze_mean_d_yaw`, `gaze_mean_d_pitch` | Mean frame-to-frame yaw / pitch change |
| `rh_vel_mean`, `rh_vel_std` | Mean / standard deviation of right-hand velocity |
| `lh_vel_mean`, `lh_vel_std` | Mean / standard deviation of left-hand velocity |
| `sc_vel_mean`, `sc_vel_std` | Mean / standard deviation of shoulder-centre velocity |

## 5. Missing values

Undetected face, hand or speech segments produce missing values. In the paper, they are excluded per feature in non-parametric tests and imputed with the feature median for classification and PCA.
