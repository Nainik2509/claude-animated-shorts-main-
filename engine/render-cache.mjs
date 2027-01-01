import {spawnSync} from 'node:child_process';

// FFprobe CSV can contain a trailing comma/side-data fields. Read structured
// stream metadata so a valid completed segment isn't unnecessarily rendered again.
export function validRenderSegment(path, {frames, width, height, fps = 30}) {
  try {
    const result = spawnSync('ffprobe', [
      '-v', 'error', '-select_streams', 'v:0', '-show_entries',
      'stream=codec_name,width,height,nb_frames,r_frame_rate', '-of', 'json', path,
    ], {encoding: 'utf8', timeout: 15000});
    if (result.status !== 0) return false;
    const stream = JSON.parse(result.stdout).streams?.[0];
    if (!stream || stream.nb_frames === undefined) return false;
    const [n, d = 1] = String(stream.r_frame_rate).split('/').map(Number);
    return stream.codec_name === 'h264' && Number(stream.nb_frames) === frames &&
      stream.width === width && stream.height === height && d > 0 &&
      Math.abs(n / d - fps) < 1e-6;
  } catch {
    return false;
  }
}
