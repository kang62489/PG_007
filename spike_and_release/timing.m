clear all; close all;clc;
load '2025_08_27-0000 Copy Export.mat'

idx_enable = find(c005_IN_14>4.8, 1);
enable_time = c001_Time(idx_enable);

% --- Find ALL pulses ---%
rise_threshold = 3.4;
fall_threshold = 0.2;

% Initialize arrays
idx_rise = [];
idx_fall = [];
pulse_times = [];

search_start = 1;
pulse_count = 0;

% Loop until no more pulses are found
while search_start < length(c006_IN_15)
    % Find next rise edge
    rise_idx = find(c006_IN_15(search_start:end) > rise_threshold, 1);
    if isempty(rise_idx)
        break;  % No more rises found
    end
    rise_idx = search_start + rise_idx - 1;
    
    % Find corresponding fall edge
    fall_idx = find(c006_IN_15(rise_idx:end) < fall_threshold, 1);
    if isempty(fall_idx)
        break;  % No fall found for this rise
    end
    fall_idx = rise_idx + fall_idx - 1;
    
    % Store the pulse
    pulse_count = pulse_count + 1;
    idx_rise(pulse_count) = rise_idx;
    idx_fall(pulse_count) = fall_idx;
    pulse_times(pulse_count, :) = [c001_Time(rise_idx), c001_Time(fall_idx)];
    
    % Move search start past this pulse
    search_start = fall_idx + 1;
end

fprintf('Found %d pulses\n', pulse_count);
fprintf("First_delay = %g ms\n", 1000*(c001_Time(idx_rise(1))-enable_time(1)));
fprintf("Average_first_lines_period = %g ms\n", 1000*(mean(diff(c001_Time(idx_rise)))))
fprintf('First_line_pulse_width = %g ms\n', 1000*(c001_Time(idx_fall(1))-c001_Time(idx_rise(1))))


%% Plotting
figure; 
plot(c001_Time, c005_IN_14, '.-k'); hold on; grid on; grid minor;
plot(c001_Time(idx_enable), c005_IN_14(idx_enable), 'or', 'markersize', 8);

plot(c001_Time, c006_IN_15, '.-b'); 


% Plot all rise and fall points
for i = 1:length(idx_rise)
    plot(c001_Time(idx_rise(i)), c006_IN_15(idx_rise(i)), 'or', 'markersize', 8);
    plot(c001_Time(idx_fall(i)), c006_IN_15(idx_fall(i)), 'og', 'markersize', 8);
end

hold off;
legend('SMA_2 acquired enable', 'High', 'SMA_4 Show time of "First Line"', 'High', 'Low', 'Location', 'northwest', ...
    'Fontsize', 10, 'Fontweight', 'Bold');
xlabel("time (seconds)"); ylabel('Voltage (volts)');
title("Camera SMA (Input #2/Output #4) TTL signals");
xlim([21.5, 21.7])


%% Try alignment
load '2025_06_11-0003 Copy Export.mat'
load ach.mat

% load '2025_06_11-0013 Copy Export.mat'
% load ach_06_11_0012.mat


% ACh = ACh(1:end-1, :);

spikes_time = c001_Time(idx_rise(2):idx_rise(end-1))-c001_Time(idx_rise(2));
spikes_amp = c002_Prim_01(idx_rise(2):idx_rise(end-1));

min_spikes_amp = min(spikes_amp)
min_ACh_amp = min(ACh(:,2))

max_spikes_amp = max(spikes_amp)
max_ACh_amp = max(ACh(:,2))

ACh(:, 2) = (ACh(:, 2) - min_ACh_amp) / (max_ACh_amp - min_ACh_amp) * ...
                 (max_spikes_amp - min_spikes_amp) + min_spikes_amp;

figure;
plot(ACh(:,1)*1000, ACh(:,2), 'r-o', 'linewidth', 1.5); hold on;
grid on; grid minor
plot(spikes_time*1000, spikes_amp, 'b-', 'linewidth', 1)
ax = gca;
ax.XAxis.Exponent = 0;  % This part still needs direct property access
ax.YAxis.Exponent = 0;
title("Align z stack ploting of images to corresponding spikes");
xlabel('time (millieconds)'); ylabel('A.U.')
xtickformat('%.0f')
