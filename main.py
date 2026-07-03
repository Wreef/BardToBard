import copy
from collections import defaultdict
from dataclasses import dataclass
import asyncio
import ctypes
import ctypes.util
import os
import platform
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

import flet as ft
import mido
from mido import Message, MetaMessage, MidiFile, MidiTrack


def load_midi_safe(file_path: Path) -> MidiFile:
    return MidiFile(file_path, clip=True)


GM_INSTRUMENTS = [
    "Acoustic Grand Piano",
    "Bright Acoustic Piano",
    "Electric Grand Piano",
    "Honky-tonk Piano",
    "Electric Piano 1",
    "Electric Piano 2",
    "Harpsichord",
    "Clavinet",
    "Celesta",
    "Glockenspiel",
    "Music Box",
    "Vibraphone",
    "Marimba",
    "Xylophone",
    "Tubular Bells",
    "Dulcimer",
    "Drawbar Organ",
    "Percussive Organ",
    "Rock Organ",
    "Church Organ",
    "Reed Organ",
    "Accordion",
    "Harmonica",
    "Tango Accordion",
    "Acoustic Guitar (nylon)",
    "Acoustic Guitar (steel)",
    "Electric Guitar (jazz)",
    "Electric Guitar (clean)",
    "Electric Guitar (muted)",
    "Overdriven Guitar",
    "Distortion Guitar",
    "Guitar Harmonics",
    "Acoustic Bass",
    "Electric Bass (finger)",
    "Electric Bass (pick)",
    "Fretless Bass",
    "Slap Bass 1",
    "Slap Bass 2",
    "Synth Bass 1",
    "Synth Bass 2",
    "Violin",
    "Viola",
    "Cello",
    "Contrabass",
    "Tremolo Strings",
    "Pizzicato Strings",
    "Orchestral Harp",
    "Timpani",
    "String Ensemble 1",
    "String Ensemble 2",
    "SynthStrings 1",
    "SynthStrings 2",
    "Choir Aahs",
    "Voice Oohs",
    "Synth Voice",
    "Orchestra Hit",
    "Trumpet",
    "Trombone",
    "Tuba",
    "Muted Trumpet",
    "French Horn",
    "Brass Section",
    "SynthBrass 1",
    "SynthBrass 2",
    "Soprano Sax",
    "Alto Sax",
    "Tenor Sax",
    "Baritone Sax",
    "Oboe",
    "English Horn",
    "Bassoon",
    "Clarinet",
    "Piccolo",
    "Flute",
    "Recorder",
    "Pan Flute",
    "Blown Bottle",
    "Shakuhachi",
    "Whistle",
    "Ocarina",
    "Lead 1 (square)",
    "Lead 2 (sawtooth)",
    "Lead 3 (calliope)",
    "Lead 4 (chiff)",
    "Lead 5 (charang)",
    "Lead 6 (voice)",
    "Lead 7 (fifths)",
    "Lead 8 (bass + lead)",
    "Pad 1 (new age)",
    "Pad 2 (warm)",
    "Pad 3 (polysynth)",
    "Pad 4 (choir)",
    "Pad 5 (bowed)",
    "Pad 6 (metallic)",
    "Pad 7 (halo)",
    "Pad 8 (sweep)",
    "FX 1 (rain)",
    "FX 2 (soundtrack)",
    "FX 3 (crystal)",
    "FX 4 (atmosphere)",
    "FX 5 (brightness)",
    "FX 6 (goblins)",
    "FX 7 (echoes)",
    "FX 8 (sci-fi)",
    "Sitar",
    "Banjo",
    "Shamisen",
    "Koto",
    "Kalimba",
    "Bag pipe",
    "Fiddle",
    "Shanai",
    "Tinkle Bell",
    "Agogo",
    "Steel Drums",
    "Woodblock",
    "Taiko Drum",
    "Melodic Tom",
    "Synth Drum",
    "Reverse Cymbal",
    "Guitar Fret Noise",
    "Breath Noise",
    "Seashore",
    "Bird Tweet",
    "Telephone Ring",
    "Helicopter",
    "Applause",
    "Gunshot",
]

INSTRUMENT_NAME_MAP = {
    # 🎹 PIANOS
    "Piano": "Piano",
    "Harpsichord": "Lute",
    "Clavinet": "Lute",

    # 🔔 PERCUSSÃO TONAL
    "Celesta": "Harp",
    "Glockenspiel": "Harp",
    "Music Box": "Harp",
    "Vibraphone": "Harp",
    "Marimba": "Harp",
    "Xylophone": "Harp",
    "Tubular Bells": "Harp",
    "Dulcimer": "Harp",

    # 🎹 ÓRGÃOS E TECLAS
    "Organ": "Viola",
    "Accordion": "Viola",
    "Harmonica": "Viola",

    # 🎸 GUITARRAS
    "Acoustic Guitar": "Lute",
    "Guitar Harmonics": "Lute",
    "Overdriven Guitar": "ElectricGuitarOverdriven",
    "Distortion Guitar": "ElectricGuitarOverdriven",
    "Electric Guitar (clean)": "ElectricGuitarClean",
    "Electric Guitar (jazz)": "ElectricGuitarClean",
    "Electric Guitar (muted)": "ElectricGuitarMuted",

    # 🎸 BAIXOS
    "Bass": "DoubleBass",
    "Contrabass": "DoubleBass",

    # 🎻 STRINGS
    "Violin": "Violin",
    "Viola": "Viola",
    "Cello": "Cello",
    "String": "Viola",
    "Tremolo Strings": "Violin",
    "Pizzicato Strings": "Lute",
    "String Ensemble": "Viola",
    "SynthStrings": "Viola",

    # 🎤 CORAL / VOZ
    "Choir": "Cello",
    "Voice": "Viola",
    "Orchestra Hit": "Violin",

    # 🎺 BRASS
    "Trumpet": "Trumpet",
    "Trombone": "Trombone",
    "Tuba": "Tuba",
    "Muted Trumpet": "Trumpet",
    "French Horn": "Horn",
    "Horn": "Horn",
    "Brass": "Horn",
    "SynthBrass": "Horn",

    # 🎷 SAXES
    "Sax": "Saxophone",

    # 🌬 WOODWINDS
    "Oboe": "Oboe",
    "English Horn": "Oboe",
    "Bassoon": "Clarinet",
    "Clarinet": "Clarinet",

    # 🎶 FLUTES
    "Flute": "Flute",
    "Piccolo": "Flute",
    "Recorder": "Flute",
    "Pan Flute": "Panpipes",
    "Blown Bottle": "Flute",
    "Shakuhachi": "Flute",
    "Whistle": "Flute",
    "Ocarina": "Flute",

    # 🪕 ÉTNICOS
    "Sitar": "Sitar: Lute",
    "Banjo": "Banjo: Lute",
    "Shamisen": "Shamisen: Lute",
    "Koto": "Koto: Harp",
    "Kalimba": "Kalimba: Harp",
    "Bag pipe": "Bag pipe: Oboe",
    "Fiddle": "Fiddle: Violin",
    "Shanai": "Shanai: Oboe",

    # 🥁 PERCUSSÃO
    "Timpani": "Timpani",
    "Taiko Drum": "Taiko Drum: BassDrum",
    "Melodic Tom": "Melodic Tom: Bongo",
    "Synth Drum": "Synth Drum: SnareDrum",
    "Agogo": "Bongo",
    "Woodblock": "Woodblock: Bongo",
    "Steel Drums": "Steel Drums: Bongo",
    "Reverse Cymbal": "Reverse Cymbal: Cymbal",

    # 🌊 PADS
    "Pad 1": "Pad: Flute",
    "Pad 2": "Pad: Viola",
    "Pad 3": "Pad: Violin",
    "Pad 4": "Pad: Oboe",
    "Pad 5": "Pad: Cello",
    "Pad 6": "Pad: Harp",
    "Pad 7": "Pad: Flute",
    "Pad 8": "Pad: Violin",
    "Pad": "Pad: Viola",

    # 🎛 LEADS
    "Lead 1": "Lead: Clarinet",
    "Lead 2": "Lead: Trumpet",
    "Lead 3": "Lead: Flute",
    "Lead 4": "Lead: Oboe",
    "Lead 5": "Lead: Violin",
    "Lead 6": "Lead: Viola",
    "Lead 7": "Lead: Horn",
    "Lead 8": "Lead: Cello",
    "Lead": "Lead: Violin",

    # 🌌 FX
    "FX 1": "FX: Flute",
    "FX 2": "FX: Violin",
    "FX 3": "FX: Harp",
    "FX 4": "FX: Viola",
    "FX 5": "FX: Trumpet",
    "FX 6": "FX: Clarinet",
    "FX 7": "FX: Flute",
    "FX 8": "FX: Electric Guitar: Special",
    "FX": "FX: Viola",

    # 🔊 SONS NÃO MUSICAIS
    "Seashore": "Seashore: Flute",
    "Bird Tweet": "Bird Tweet: Flute",
    "Breath Noise": "Breath Noise: Flute",
    "Telephone": "Telephone: Clarinet",
    "Helicopter": "Helicopter: Trombone",
    "Applause": "Applause: Snare Drum",
    "Gunshot": "Gunshot: Snare Drum",
}


@dataclass(frozen=True)
class NoteInstance:
    id: int
    note: int
    channel: int
    velocity: int
    start_time: int


class MidiChordRemover:
    def __init__(self, midi: MidiFile):
        self.midi = midi

    @staticmethod
    def _track_display_name(track: MidiTrack, index: int) -> str:
        name = None
        for msg in track:
            if msg.is_meta and msg.type == "track_name":
                name = getattr(msg, "name", None)
                break
        if name:
            return f"{index} - {name}"
        return f"{index} - Track sem nome"

    def get_track_options(self) -> List[tuple[str, str]]:
        options = []
        for i, track in enumerate(self.midi.tracks):
            label = self._track_display_name(track, i)
            options.append((str(i), label))
        return options

    def create_chord_removed_track(self, track_index: int, max_simultaneous: int) -> MidiTrack:
        source_track = self.midi.tracks[track_index]

        abs_time = 0
        events_by_time: Dict[int, List[object]] = defaultdict(list)

        for msg in source_track:
            abs_time += msg.time
            events_by_time[abs_time].append(copy.copy(msg))

        all_times = sorted(events_by_time.keys())

        new_track = MidiTrack()
        out_events: List[tuple[int, object]] = []

        new_name = f"Acordes removidos - track {track_index} - max {max_simultaneous}"
        out_events.append((0, MetaMessage("track_name", name=new_name, time=0)))

        source_open: Dict[tuple[int, int], List[int]] = defaultdict(list)
        kept_ids: Set[int] = set()

        note_instances: Dict[int, NoteInstance] = {}
        next_note_id = 1

        for t in all_times:
            msgs = events_by_time[t]

            note_offs = []
            note_ons = []
            others = []

            for msg in msgs:
                is_note_on = msg.type == "note_on" and msg.velocity > 0
                is_note_off = msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0)

                if is_note_off:
                    note_offs.append(msg)
                elif is_note_on:
                    note_ons.append(msg)
                elif not (msg.is_meta and msg.type == "end_of_track"):
                    others.append(msg)

            for msg in note_offs:
                key = (msg.note, getattr(msg, "channel", 0))
                if source_open[key]:
                    note_id = source_open[key].pop(0)

                    if note_id in kept_ids:
                        out_events.append((t, copy.copy(msg)))
                        kept_ids.remove(note_id)

            for msg in others:
                out_events.append((t, copy.copy(msg)))

            started_now_ids = []
            started_now_msgs: Dict[int, object] = {}

            for msg in note_ons:
                note_id = next_note_id
                next_note_id += 1

                inst = NoteInstance(
                    id=note_id,
                    note=msg.note,
                    channel=getattr(msg, "channel", 0),
                    velocity=msg.velocity,
                    start_time=t,
                )
                note_instances[note_id] = inst

                key = (inst.note, inst.channel)
                source_open[key].append(note_id)

                started_now_ids.append(note_id)
                started_now_msgs[note_id] = copy.copy(msg)

            chosen_now = set(
                sorted(
                    started_now_ids,
                    key=lambda nid: (
                        note_instances[nid].note,
                        note_instances[nid].channel,
                        -note_instances[nid].id,
                    ),
                    reverse=True,
                )[:max_simultaneous]
            )

            for nid in sorted(
                chosen_now,
                key=lambda nid: (
                    note_instances[nid].note,
                    note_instances[nid].channel,
                    -note_instances[nid].id,
                ),
                reverse=True,
            ):
                out_events.append((t, started_now_msgs[nid]))
                kept_ids.add(nid)

        if all_times:
            end_time = all_times[-1]
            for nid in sorted(
                kept_ids,
                key=lambda nid: (
                    note_instances[nid].note,
                    note_instances[nid].channel,
                    -note_instances[nid].id,
                ),
                reverse=True,
            ):
                inst = note_instances[nid]
                out_events.append(
                    (
                        end_time,
                        Message(
                            "note_off",
                            note=inst.note,
                            velocity=0,
                            channel=inst.channel,
                            time=0,
                        ),
                    )
                )

        previous_time = 0
        for event_time, msg in out_events:
            msg_copy = copy.copy(msg)
            msg_copy.time = event_time - previous_time
            new_track.append(msg_copy)
            previous_time = event_time

        new_track.append(MetaMessage("end_of_track", time=0))
        return new_track

    def build_output_midi(self, track_index: int, max_simultaneous: int) -> MidiFile:
        output_type = 1 if self.midi.type == 0 else self.midi.type

        new_mid = MidiFile(type=output_type, ticks_per_beat=self.midi.ticks_per_beat)

        for track in self.midi.tracks:
            copied = MidiTrack()
            for msg in track:
                copied.append(copy.copy(msg))
            new_mid.tracks.append(copied)

        processed_track = self.create_chord_removed_track(track_index, max_simultaneous)
        new_mid.tracks.append(processed_track)
        return new_mid

@dataclass
class PitchNoteSeg:
    pitch: int
    velocity: int
    channel: int
    start: int
    end: int


def clamp_pitch(value: int, lo: int = 0, hi: int = 127) -> int:
    return max(lo, min(hi, value))



FF14_PROGRAMS = {
    "Piano": 0,
    "Violin": 40,
    "Viola": 41,
    "Cello": 42,
    "DoubleBass": 43,
    "Fiddle": 45,
    "Harp": 46,
    "Timpani": 47,
    "Trumpet": 56,
    "Trombone": 57,
    "Tuba": 58,
    "Horn": 60,
    "Saxophone": 65,
    "Oboe": 68,
    "Clarinet": 71,
    "Fife": 72,
    "Flute": 73,
    "Panpipes": 75,
    "Lute": 25,
    "ElectricGuitarClean": 27,
    "ElectricGuitarMuted": 28,
    "ElectricGuitarOverdriven": 29,
    "PowerChords": 30,
    "Special": 31,
    "Bongo": 116,
    "BassDrum": 117,
    "SnareDrum": 118,
    "Cymbal": 119,
}

# Ajustes do preview para aproximar o comportamento percebido no Midibard2/FFXIV.
# O preview ignora a velocity original do MIDI e usa valores fixos.
MIDIBARD2_DEFAULT_VELOCITY = 115
MIDIBARD2_CYMBAL_VELOCITY = 127
MIDIBARD2_POWERCHORDS_OCTAVE_SHIFT = 12


FF14_TRACK_NAME_ALIASES = {
    "bassdrum": "BassDrum",
    "bass drum": "BassDrum",
    "snaredrum": "SnareDrum",
    "snare drum": "SnareDrum",
    "cymbal": "Cymbal",
    "cymbals": "Cymbal",
    "bongo": "Bongo",
    "bongos": "Bongo",
    "electricguitarclean": "ElectricGuitarClean",
    "clean guitar": "ElectricGuitarClean",
    "electricguitarmuted": "ElectricGuitarMuted",
    "muted guitar": "ElectricGuitarMuted",
    "electricguitaroverdriven": "ElectricGuitarOverdriven",
    "overdriven guitar": "ElectricGuitarOverdriven",
    "powerchords": "PowerChords",
    "power chords": "PowerChords",
    "doublebass": "DoubleBass",
    "double bass": "DoubleBass",
    "panpipes": "Panpipes",
    "pan pipes": "Panpipes",
}


def get_default_ff14_sf2_path() -> Optional[Path]:
    candidates = [
        Path(__file__).with_name("FF14-c3c6.sf2"),
        Path.cwd() / "FF14-c3c6.sf2",
        Path("/mnt/data/FF14-c3c6.sf2"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def _default_audio_driver() -> str:
    system = platform.system().lower()
    if "windows" in system:
        return "dsound"
    if "darwin" in system:
        return "coreaudio"
    return "alsa"


def _load_fluidsynth_module():
    """Carrega pyFluidSynth usando libfluidsynth-3.dll quando ela estiver ao lado do app."""
    app_dir = Path(__file__).resolve().parent
    dll_path = app_dir / "libfluidsynth-3.dll"

    if platform.system().lower().startswith("win") and dll_path.exists():
        os.environ["PATH"] = str(app_dir) + os.pathsep + os.environ.get("PATH", "")
        try:
            os.add_dll_directory(str(app_dir))
        except Exception:
            pass

        original_find_library = ctypes.util.find_library

        def patched_find_library(name):
            if name in ("fluidsynth", "libfluidsynth", "libfluidsynth-3"):
                return str(dll_path)
            return original_find_library(name)

        ctypes.util.find_library = patched_find_library
        ctypes.CDLL(str(dll_path))

    import fluidsynth
    return fluidsynth


class MidiBard2LivePlayer:
    def __init__(self):
        self.gain = 0.6
        self.selected_tracks: Optional[Set[int]] = None
        self.fs = None
        self.thread: Optional[threading.Thread] = None
        self.stop_event = threading.Event()
        self.pause_event = threading.Event()
        self.lock = threading.Lock()
        self.is_playing = False
        self.is_paused = False
        self.status_callback = lambda text, color=None: None

    def set_volume(self, gain: float):
        self.gain = max(0.0, min(2.0, gain))

        with self.lock:
            if self.fs:
                try:
                    self.fs.setting("synth.gain", self.gain)
                except Exception:
                    try:
                        self.fs.set_gain(self.gain)
                    except Exception:
                        pass
    def set_selected_tracks(self, selected_tracks: Optional[Set[int]]):
     self.selected_tracks = selected_tracks
    def start(self, midi_path: Path, sf2_path: Path, selected_tracks: Optional[Set[int]] = None):
        self.stop()

        if not midi_path.exists():
            self.status_callback(f"MIDI não encontrado: {midi_path}", "red")
            return
        if not sf2_path.exists():
            self.status_callback(f"SoundFont não encontrado: {sf2_path}", "red")
            return

        self.stop_event.clear()
        self.pause_event.clear()
        self.is_playing = True
        self.is_paused = False
        self.thread = threading.Thread(
            target=self._play_worker,
            args=(midi_path, sf2_path, selected_tracks),
            daemon=True,
        )
        self.thread.start()

    def pause_or_resume(self):
        if not self.is_playing:
            return
        if self.pause_event.is_set():
            self.pause_event.clear()
            self.is_paused = False
            self.status_callback("Tocando preview.", "green")
        else:
            self.pause_event.set()
            self.is_paused = True
            self._all_notes_off()
            self.status_callback("Preview pausado.", "orange")

    def stop(self):
        self.stop_event.set()
        self.pause_event.clear()

        try:
            self._all_notes_off()
        except Exception:
            pass

        if self.thread and self.thread.is_alive():
            try:
                self.thread.join(timeout=1.0)
            except RuntimeError:
                pass

        with self.lock:
            if self.fs:
                try:
                    self.fs.delete()
                except Exception:
                    pass
                self.fs = None

        self.is_playing = False
        self.is_paused = False

    def _sleep_respecting_pause(self, seconds: float) -> bool:
        end = time.monotonic() + max(0, seconds)
        while time.monotonic() < end:
            if self.stop_event.is_set():
                return False
            while self.pause_event.is_set() and not self.stop_event.is_set():
                time.sleep(0.05)
                end += 0.05
            time.sleep(min(0.002, max(0, end - time.monotonic())))
        return not self.stop_event.is_set()

    def _all_notes_off(self):
        with self.lock:
            if not self.fs:
                return
            for channel in range(16):
                try:
                    self.fs.cc(channel, 123, 0)
                    self.fs.cc(channel, 120, 0)
                except Exception:
                    pass

    def _play_worker(self, midi_path: Path, sf2_path: Path, selected_tracks: Optional[Set[int]] = None):
        try:
            self.status_callback("Carregando o driver de audio...", "orange")
            fluidsynth = _load_fluidsynth_module()
            self.fs = fluidsynth.Synth(
                gain=self.gain,
                samplerate=44100
            )
            try:
                self.fs.start(driver=_default_audio_driver())
            except Exception:
                self.fs.start()
            sfid = self.fs.sfload(str(sf2_path))

            mid = mido.MidiFile(str(midi_path), clip=True)

            def get_source_track_index(track: MidiTrack) -> Optional[int]:
                for msg in track:
                    if msg.is_meta and msg.type == "track_name":
                        name = str(getattr(msg, "name", ""))
                        if name.startswith("[src:"):
                            try:
                                return int(name.split("]", 1)[0].replace("[src:", ""))
                            except Exception:
                                return None
                return None

            events = []
            for track_index, track in enumerate(mid.tracks):
                source_index = get_source_track_index(track)

                if source_index is not None:
                    if self.selected_tracks is not None and source_index not in self.selected_tracks:
                        continue

                abs_tick = 0
                for msg in track:
                    abs_tick += msg.time
                    events.append((abs_tick, track_index, msg))
            events.sort(key=lambda item: (item[0], item[1]))

            tempo = 500000
            ticks_per_beat = mid.ticks_per_beat
            last_tick = 0

            channel_programs = {channel: FF14_PROGRAMS["Piano"] for channel in range(16)}

            for channel in range(16):
                self.fs.program_select(channel, sfid, 0, FF14_PROGRAMS["Piano"])

            self.status_callback("Tocando preview.", "green")

            for abs_tick, _track_index, msg in events:
                if self.stop_event.is_set():
                    break

                delta_ticks = abs_tick - last_tick
                last_tick = abs_tick
                delay = mido.tick2second(delta_ticks, ticks_per_beat, tempo)
                if not self._sleep_respecting_pause(delay):
                    break

                if msg.is_meta:
                    if msg.type == "set_tempo":
                        tempo = msg.tempo
                    continue

                channel = getattr(msg, "channel", 0)

                if msg.type == "program_change":
                    channel_programs[channel] = msg.program
                    self.fs.program_select(channel, sfid, 0, msg.program)
                elif msg.type == "control_change":
                    self.fs.cc(channel, msg.control, msg.value)
                elif msg.type == "note_on":
                    current_program = channel_programs.get(channel)
                    is_cymbal_channel = current_program == FF14_PROGRAMS["Cymbal"]
                    is_powerchords_channel = current_program == FF14_PROGRAMS["PowerChords"]

                    note = msg.note
                    if is_powerchords_channel:
                        # O preset PowerChords do soundfont fica grave no preview.
                        # Esta transposição afeta só a reprodução dentro do app, não altera o MIDI salvo.
                        note = min(127, note + MIDIBARD2_POWERCHORDS_OCTAVE_SHIFT)

                    if msg.velocity == 0:
                        # Cymbal usa sample longo. O note_off cedo corta a cauda e dá sensação de engasgo.
                        if not is_cymbal_channel:
                            self.fs.noteoff(channel, note)
                    else:
                        # Simulação Midibard2/FFXIV: ignora a velocity original do MIDI.
                        # Na prática o jogo soa mais próximo de uma intensidade fixa do que
                        # de um sintetizador GM tradicional respeitando a dinâmica do arquivo.
                        velocity = (
                            MIDIBARD2_CYMBAL_VELOCITY
                            if is_cymbal_channel
                            else MIDIBARD2_DEFAULT_VELOCITY
                        )
                        self.fs.noteon(channel, note, velocity)
                elif msg.type == "note_off":
                    current_program = channel_programs.get(channel)
                    is_cymbal_channel = current_program == FF14_PROGRAMS["Cymbal"]
                    is_powerchords_channel = current_program == FF14_PROGRAMS["PowerChords"]

                    note = msg.note
                    if is_powerchords_channel:
                        # Precisa desligar a mesma nota transposta que foi ligada no note_on.
                        note = min(127, note + MIDIBARD2_POWERCHORDS_OCTAVE_SHIFT)

                    # Cymbal usa sample longo. Deixa o sample terminar naturalmente.
                    if not is_cymbal_channel:
                        self.fs.noteoff(channel, note)
                # O MIDI de preview já vem sem pitch bend/program change original.

            self._all_notes_off()
            if not self.stop_event.is_set():
                self.status_callback("Preview finalizado.", "green")

        except Exception as exc:
            self.status_callback(
                "Erro ao tocar dentro do Flet: "
                f"{exc}. Verifique se o pacote fluidsynth está instalado e se libfluidsynth-3.dll está na pasta do app.",
                "red",
            )
        finally:
            with self.lock:
                if self.fs:
                    try:
                        self.fs.delete()
                    except Exception:
                        pass
                    self.fs = None
            self.is_playing = False
            self.is_paused = False


class MidiBard2PreviewBuilder:
    """
    Cria um MIDI/WAV de preview simulando a lógica básica do Midibard2:
    - ignora pitch bend;
    - ignora program_change do arquivo original;
    - ignora control_change/bank select/expression do arquivo original;
    - escolhe o instrumento pelo nome da track;
    - mantém apenas notas e eventos globais de tempo/compasso.
    """

    IGNORED_CHANNEL_MESSAGES = {
        "program_change",
        "pitchwheel",
        "control_change",
        "aftertouch",
        "polytouch",
    }

    GLOBAL_META_TYPES = {
        "set_tempo",
        "time_signature",
        "key_signature",
        "marker",
        "cue_marker",
        "lyrics",
        "text",
    }

    @staticmethod
    def _track_name(track: MidiTrack, index: int) -> str:
        for msg in track:
            if msg.is_meta and msg.type == "track_name":
                name = getattr(msg, "name", None)
                if name:
                    return str(name).strip()
        return f"Track {index}"

    @staticmethod
    def _norm(text: str) -> str:
        return "".join(ch.lower() for ch in text if ch.isalnum())

    @classmethod
    def instrument_from_track_name(cls, track_name: str) -> str:
        raw = track_name.strip()
        raw_lower = raw.lower()
        compact = cls._norm(raw)

        for alias, instrument in FF14_TRACK_NAME_ALIASES.items():
            if cls._norm(alias) in compact or alias in raw_lower:
                return instrument

        for instrument in sorted(FF14_PROGRAMS.keys(), key=len, reverse=True):
            if cls._norm(instrument) in compact:
                return instrument

        # fallback: tenta reaproveitar o mapa GM -> FF14 já usado pelo app
        name = MidiChannelSplitter.normalize_instrument_name(MidiChannelSplitter.__new__(MidiChannelSplitter), raw)
        if name in FF14_PROGRAMS:
            return name
        if ":" in name:
            base = name.split(":")[-1].strip().replace(" ", "")
            if base in FF14_PROGRAMS:
                return base

        return "Piano"

    @staticmethod
    def _next_channel(used_count: int) -> int:
        channels = [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15]
        return channels[used_count % len(channels)]

    def __init__(self, midi: MidiFile):
        self.midi = midi

    def build_preview_midi(self, selected_track_indexes: Optional[Set[int]] = None) -> tuple[MidiFile, List[str]]:
        out = MidiFile(type=1, ticks_per_beat=self.midi.ticks_per_beat)
        report: List[str] = []

        conductor_events: List[tuple[int, object]] = []
        for track in self.midi.tracks:
            abs_time = 0
            for msg in track:
                abs_time += msg.time
                if msg.is_meta and msg.type in self.GLOBAL_META_TYPES:
                    conductor_events.append((abs_time, copy.copy(msg)))

        conductor_events.sort(key=lambda item: item[0])
        conductor = MidiTrack()
        conductor.append(MetaMessage("track_name", name="Midibard2 Preview - tempo", time=0))
        previous = 0
        for at, msg in conductor_events:
            msg.time = max(0, at - previous)
            conductor.append(msg)
            previous = at
        conductor.append(MetaMessage("end_of_track", time=0))
        out.tracks.append(conductor)

        created = 0
        for index, track in enumerate(self.midi.tracks):
            if selected_track_indexes is not None and index not in selected_track_indexes:
                continue
            track_name = self._track_name(track, index)
            instrument = self.instrument_from_track_name(track_name)
            program = FF14_PROGRAMS[instrument]
            channel = self._next_channel(created)

            note_events: List[tuple[int, object]] = []
            abs_time = 0
            has_notes = False

            for msg in track:
                abs_time += msg.time

                if msg.is_meta:
                    continue

                if msg.type in self.IGNORED_CHANNEL_MESSAGES:
                    continue

                if msg.type in {"note_on", "note_off"}:
                    copied = copy.copy(msg)
                    copied.channel = channel

                    # O MIDI de preview salvo também simula o Midibard2:
                    # ignora velocity original e usa intensidade fixa por instrumento.
                    if msg.type == "note_on" and getattr(msg, "velocity", 0) > 0:
                        copied.velocity = (
                            MIDIBARD2_CYMBAL_VELOCITY
                            if instrument == "Cymbal"
                            else MIDIBARD2_DEFAULT_VELOCITY
                        )
                        has_notes = True

                    note_events.append((abs_time, copied))

            if not has_notes:
                continue

            preview_track = MidiTrack()
            preview_track.append(
                MetaMessage("track_name", name=f"[src:{index}] {track_name}", time=0)
            )
            preview_track.append(MetaMessage("instrument_name", name=instrument, time=0))
            preview_track.append(Message("control_change", channel=channel, control=0, value=0, time=0))
            preview_track.append(Message("program_change", channel=channel, program=program, time=0))

            previous = 0
            for at, msg in sorted(note_events, key=lambda item: item[0]):
                msg.time = max(0, at - previous)
                preview_track.append(msg)
                previous = at

            preview_track.append(MetaMessage("end_of_track", time=0))
            out.tracks.append(preview_track)
            report.append(f"{track_name} -> {instrument} / program {program} / channel {channel + 1}")
            created += 1

        return out, report

    @staticmethod
    def render_wav_with_fluidsynth(midi_path: Path, sf2_path: Path, wav_path: Path) -> None:
        exe = shutil.which("fluidsynth")
        if not exe:
            raise RuntimeError("FluidSynth não encontrado no PATH.")

        subprocess.run(
            [exe, "-ni", str(sf2_path), str(midi_path), "-F", str(wav_path), "-r", "44100"],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )


class MidiPitchBendConverter:
    def __init__(self, midi: MidiFile):
        self.midi = midi

    @staticmethod
    def _track_display_name(track: MidiTrack, index: int) -> str:
        name = None
        for msg in track:
            if msg.is_meta and msg.type == "track_name":
                name = getattr(msg, "name", None)
                break
        if name:
            return f"{index} - {name}"
        return f"{index} - Track sem nome"
    
    def track_has_pitch_bend(self, track_index: int) -> bool:
        for msg in self.midi.tracks[track_index]:
            if msg.type == "pitchwheel":
                return True
        return False

    def get_track_options(self) -> List[tuple[str, str]]:
        options = []
        for i, track in enumerate(self.midi.tracks):
            label = self._track_display_name(track, i)
            options.append((str(i), label))
        return options

    def _get_source_track_name(self, track_index: int) -> str:
        track = self.midi.tracks[track_index]
        for msg in track:
            if msg.is_meta and msg.type == "track_name":
                name = getattr(msg, "name", None)
                if name:
                    return name
        return f"Track {track_index}"
    
    def _get_source_instrument_name(self, track_index: int) -> Optional[str]:
        track = self.midi.tracks[track_index]
        for msg in track:
            if msg.is_meta and msg.type == "instrument_name":
                name = getattr(msg, "name", None)
                if name:
                    return name
        return None

    @staticmethod
    def _bend_to_semitones(bend: int, semitone_range: float) -> float:
        return (bend / 8192.0) * semitone_range
    
    def suggest_range(self, track_index: int) -> int:
        max_bend = 0

        for msg in self.midi.tracks[track_index]:
            if msg.type == "pitchwheel":
                max_bend = max(max_bend, abs(msg.pitch))

        if max_bend > 6000:
            return 12
        return 2

    @staticmethod
    def _merge_adjacent_segments(segs: List[PitchNoteSeg]) -> List[PitchNoteSeg]:
        if not segs:
            return []

        segs = sorted(
            segs,
            key=lambda s: (s.channel, s.start, s.end, s.pitch, s.velocity),
        )

        merged = [segs[0]]
        for seg in segs[1:]:
            last = merged[-1]
            if (
                seg.channel == last.channel
                and seg.pitch == last.pitch
                and seg.velocity == last.velocity
                and seg.start == last.end
            ):
                last.end = seg.end
            else:
                merged.append(seg)

        return [seg for seg in merged if seg.end > seg.start]

    def create_nobend_track(
        self,
        track_index: int,
        semitone_range: float = 2.0,
    ) -> MidiTrack:
        source_track = self.midi.tracks[track_index]

        abs_msgs: List[Tuple[int, object]] = []
        abs_time = 0
        for msg in source_track:
            abs_time += msg.time
            abs_msgs.append((abs_time, copy.copy(msg)))

        current_bend: Dict[int, int] = {ch: 0 for ch in range(16)}
        active_notes: Dict[Tuple[int, int], List[Tuple[int, int, int]]] = defaultdict(list)
        segments: List[PitchNoteSeg] = []
        other_events: List[Tuple[int, object]] = []

        def adjusted_pitch(orig_pitch: int, bend_val: int) -> int:
            semis = self._bend_to_semitones(bend_val, semitone_range)
            return clamp_pitch(int(round(orig_pitch + semis)))

        def handle_bend_change(at_tick: int, channel: int, new_bend: int):
            keys = [key for key in active_notes.keys() if key[0] == channel]
            if not keys:
                return

            for key in keys:
                orig_pitch_list = active_notes[key]
                updated_list = []

                for start_tick, velocity, current_adj_pitch in orig_pitch_list:
                    _ch, orig_pitch = key
                    new_adj_pitch = adjusted_pitch(orig_pitch, new_bend)

                    if new_adj_pitch == current_adj_pitch:
                        updated_list.append((start_tick, velocity, current_adj_pitch))
                        continue

                    if at_tick > start_tick:
                        segments.append(
                            PitchNoteSeg(
                                pitch=current_adj_pitch,
                                velocity=velocity,
                                channel=channel,
                                start=start_tick,
                                end=at_tick,
                            )
                        )

                    updated_list.append((at_tick, velocity, new_adj_pitch))

                active_notes[key] = updated_list

        for at_tick, msg in abs_msgs:
            if msg.type == "pitchwheel":
                channel = getattr(msg, "channel", 0)
                old_bend = current_bend[channel]
                new_bend = msg.pitch

                if new_bend != old_bend:
                    handle_bend_change(at_tick, channel, new_bend)
                    current_bend[channel] = new_bend

                continue

            if msg.type == "note_on" and msg.velocity > 0:
                channel = getattr(msg, "channel", 0)
                orig_pitch = msg.note
                adj_pitch = adjusted_pitch(orig_pitch, current_bend[channel])
                key = (channel, orig_pitch)

                active_notes[key].append((at_tick, msg.velocity, adj_pitch))
                continue

            if msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0):
                channel = getattr(msg, "channel", 0)
                orig_pitch = msg.note
                key = (channel, orig_pitch)

                if active_notes[key]:
                    start_tick, velocity, current_adj_pitch = active_notes[key].pop(0)
                    if at_tick > start_tick:
                        segments.append(
                            PitchNoteSeg(
                                pitch=current_adj_pitch,
                                velocity=velocity,
                                channel=channel,
                                start=start_tick,
                                end=at_tick,
                            )
                        )

                    if not active_notes[key]:
                        del active_notes[key]
                continue

            if msg.is_meta and msg.type in {"track_name", "instrument_name", "end_of_track"}:
                continue

            other_events.append((at_tick, copy.copy(msg)))

        last_tick = abs_msgs[-1][0] if abs_msgs else 0
        for (channel, _orig_pitch), note_list in list(active_notes.items()):
            for start_tick, velocity, current_adj_pitch in note_list:
                if last_tick > start_tick:
                    segments.append(
                        PitchNoteSeg(
                            pitch=current_adj_pitch,
                            velocity=velocity,
                            channel=channel,
                            start=start_tick,
                            end=last_tick,
                        )
                    )

        segments = self._merge_adjacent_segments(segments)

        note_events: List[Tuple[int, object]] = []
        for seg in segments:
            note_events.append(
                (
                    seg.start,
                    Message(
                        "note_on",
                        note=seg.pitch,
                        velocity=seg.velocity,
                        channel=seg.channel,
                        time=0,
                    ),
                )
            )
            note_events.append(
                (
                    seg.end,
                    Message(
                        "note_off",
                        note=seg.pitch,
                        velocity=0,
                        channel=seg.channel,
                        time=0,
                    ),
                )
            )

        combined: List[Tuple[int, int, object]] = []

        for at_tick, msg in other_events:
            combined.append((at_tick, 0, msg))

        for at_tick, msg in note_events:
            priority = 1 if msg.type == "note_off" else 2
            combined.append((at_tick, priority, msg))

        combined.sort(key=lambda item: (item[0], item[1]))

        source_name = self._get_source_track_name(track_index)
        source_instrument_name = self._get_source_instrument_name(track_index)
        new_name = f"{source_name}_no_bend"

        new_track = MidiTrack()
        new_track.append(MetaMessage("track_name", name=new_name, time=0))

        if source_instrument_name:
            new_track.append(
                MetaMessage("instrument_name", name=source_instrument_name, time=0)
            )
        else:
            new_track.append(MetaMessage("instrument_name", name=new_name, time=0))

        previous_time = 0
        for at_tick, _priority, msg in combined:
            msg_copy = copy.copy(msg)
            msg_copy.time = at_tick - previous_time
            new_track.append(msg_copy)
            previous_time = at_tick

        new_track.append(MetaMessage("end_of_track", time=0))
        return new_track

    def build_output_midi(
        self,
        track_index: int,
        semitone_range: float = 2.0,
    ) -> MidiFile:
        output_type = 1 if self.midi.type == 0 else self.midi.type
        new_mid = MidiFile(type=output_type, ticks_per_beat=self.midi.ticks_per_beat)

        for track in self.midi.tracks:
            copied = MidiTrack()
            for msg in track:
                copied.append(copy.copy(msg))
            new_mid.tracks.append(copied)

        new_mid.tracks.append(self.create_nobend_track(track_index, semitone_range))
        return new_mid

class MidiVoiceSplitter:
    def __init__(self, midi: MidiFile):
        self.midi = midi

    @staticmethod
    def _track_display_name(track: MidiTrack, index: int) -> str:
        name = None
        for msg in track:
            if msg.is_meta and msg.type == "track_name":
                name = getattr(msg, "name", None)
                break
        if name:
            return f"{index} - {name}"
        return f"{index} - Track sem nome"

    def get_track_options(self) -> List[tuple[str, str]]:
        options = []
        for i, track in enumerate(self.midi.tracks):
            label = self._track_display_name(track, i)
            options.append((str(i), label))
        return options

    def _get_source_track_name(self, track_index: int) -> str:
        track = self.midi.tracks[track_index]
        for msg in track:
            if msg.is_meta and msg.type == "track_name":
                name = getattr(msg, "name", None)
                if name:
                    return name
        return f"Track {track_index}"

    def create_split_tracks(self, track_index: int, num_voices: int) -> List[MidiTrack]:
        source_track = self.midi.tracks[track_index]

        abs_time = 0
        events_by_time: Dict[int, List[object]] = defaultdict(list)

        for msg in source_track:
            abs_time += msg.time
            events_by_time[abs_time].append(copy.copy(msg))

        all_times = sorted(events_by_time.keys())
        source_name = self._get_source_track_name(track_index)

        out_events_per_voice: List[List[tuple[int, object]]] = [[] for _ in range(num_voices)]

        for voice_idx in range(num_voices):
            voice_name = f"{source_name} {voice_idx + 1}"
            out_events_per_voice[voice_idx].append(
                (0, MetaMessage("track_name", name=voice_name, time=0))
            )
            out_events_per_voice[voice_idx].append(
                (0, MetaMessage("instrument_name", name=voice_name, time=0))
            )

        source_open: Dict[tuple[int, int], List[int]] = defaultdict(list)
        note_instances: Dict[int, NoteInstance] = {}
        note_to_voice: Dict[int, int] = {}
        next_note_id = 1

        for t in all_times:
            msgs = events_by_time[t]

            note_offs = []
            note_ons = []
            others = []

            for msg in msgs:
                is_note_on = msg.type == "note_on" and msg.velocity > 0
                is_note_off = msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0)

                if is_note_off:
                    note_offs.append(msg)
                elif is_note_on:
                    note_ons.append(msg)
                elif msg.is_meta and msg.type in {"end_of_track", "track_name", "instrument_name"}:
                    continue
                else:
                    others.append(msg)

            for msg in note_offs:
                key = (msg.note, getattr(msg, "channel", 0))
                if source_open[key]:
                    note_id = source_open[key].pop(0)

                    if note_id in note_to_voice:
                        voice_idx = note_to_voice.pop(note_id)
                        out_events_per_voice[voice_idx].append((t, copy.copy(msg)))

            for msg in others:
                for voice_idx in range(num_voices):
                    out_events_per_voice[voice_idx].append((t, copy.copy(msg)))

            started_now_ids = []
            started_now_msgs: Dict[int, object] = {}

            for msg in note_ons:
                note_id = next_note_id
                next_note_id += 1

                inst = NoteInstance(
                    id=note_id,
                    note=msg.note,
                    channel=getattr(msg, "channel", 0),
                    velocity=msg.velocity,
                    start_time=t,
                )
                note_instances[note_id] = inst

                key = (inst.note, inst.channel)
                source_open[key].append(note_id)

                started_now_ids.append(note_id)
                started_now_msgs[note_id] = copy.copy(msg)

            ranked_now = sorted(
                started_now_ids,
                key=lambda nid: (
                    note_instances[nid].note,
                    note_instances[nid].channel,
                    -note_instances[nid].id,
                ),
                reverse=True,
            )

            for voice_idx, nid in enumerate(ranked_now[:num_voices]):
                out_events_per_voice[voice_idx].append((t, started_now_msgs[nid]))
                note_to_voice[nid] = voice_idx

        if all_times:
            end_time = all_times[-1]
            for nid, voice_idx in list(note_to_voice.items()):
                inst = note_instances[nid]
                out_events_per_voice[voice_idx].append(
                    (
                        end_time,
                        Message(
                            "note_off",
                            note=inst.note,
                            velocity=0,
                            channel=inst.channel,
                            time=0,
                        ),
                    )
                )

        new_tracks = []

        for voice_idx in range(num_voices):
            new_track = MidiTrack()
            previous_time = 0

            for event_time, msg in out_events_per_voice[voice_idx]:
                msg_copy = copy.copy(msg)
                msg_copy.time = event_time - previous_time
                new_track.append(msg_copy)
                previous_time = event_time

            new_track.append(MetaMessage("end_of_track", time=0))
            new_tracks.append(new_track)

        return new_tracks

    def build_output_midi(self, track_index: int, num_voices: int) -> MidiFile:
        output_type = 1 if self.midi.type == 0 else self.midi.type
        new_mid = MidiFile(type=output_type, ticks_per_beat=self.midi.ticks_per_beat)

        for track in self.midi.tracks:
            copied = MidiTrack()
            for msg in track:
                copied.append(copy.copy(msg))
            new_mid.tracks.append(copied)

        split_tracks = self.create_split_tracks(track_index, num_voices)
        for track in split_tracks:
            new_mid.tracks.append(track)

        return new_mid

class MidiChannelSplitter:
    def __init__(self, midi: MidiFile):
        self.midi = midi

    def get_used_channels(self) -> List[int]:
        used = set()

        for track in self.midi.tracks:
            for msg in track:
                if (
                    hasattr(msg, "channel")
                    and msg.type == "note_on"
                    and getattr(msg, "velocity", 0) > 0
                ):
                    used.add(msg.channel)

        return sorted(used)

    def get_probable_instrument_name(self, channel: int) -> str:
        if channel == 9:
            return "Drums"

        for track in self.midi.tracks:
            for msg in track:
                if (
                    hasattr(msg, "channel")
                    and msg.channel == channel
                    and msg.type == "program_change"
                ):
                    if 0 <= msg.program < len(GM_INSTRUMENTS):
                        return GM_INSTRUMENTS[msg.program]
                    return f"Program {msg.program}"

        return "Instrumento desconhecido"

    def normalize_instrument_name(self, instrument_name: str) -> str:
        name = instrument_name.lower()

        for keyword in sorted(INSTRUMENT_NAME_MAP, key=len, reverse=True):
            if keyword.lower() in name:
                return INSTRUMENT_NAME_MAP[keyword]

        return instrument_name

    def get_final_instrument_name(self, channel: int) -> str:
        probable_name = self.get_probable_instrument_name(channel)
        return self.normalize_instrument_name(probable_name)

    def get_channel_descriptions(self) -> List[str]:
        descriptions = []
        for channel in self.get_used_channels():
            display_channel = channel + 1
            instrument_name = self.get_final_instrument_name(channel)
            descriptions.append(f"Channel {display_channel} - {instrument_name}")
        return descriptions

    def create_channel_track(self, channel: int) -> MidiTrack:
        events_by_time: Dict[int, List[object]] = defaultdict(list)

        for track in self.midi.tracks:
            abs_time = 0
            for msg in track:
                abs_time += msg.time

                if msg.is_meta and msg.type == "end_of_track":
                    continue

                if hasattr(msg, "channel") and msg.channel == channel:
                    events_by_time[abs_time].append(copy.copy(msg))

        new_track = MidiTrack()
        instrument_name = self.get_final_instrument_name(channel)

        out_events: List[tuple[int, object]] = [
            (
                0,
                MetaMessage(
                    "track_name",
                    name=instrument_name,
                    time=0,
                ),
            )
        ]

        for t in sorted(events_by_time.keys()):
            for msg in events_by_time[t]:
                out_events.append((t, msg))

        previous_time = 0
        for event_time, msg in out_events:
            msg_copy = copy.copy(msg)
            msg_copy.time = event_time - previous_time
            new_track.append(msg_copy)
            previous_time = event_time

        new_track.append(MetaMessage("end_of_track", time=0))
        return new_track

    def build_output_midi(self) -> MidiFile:
        used_channels = self.get_used_channels()

        new_mid = MidiFile(type=1, ticks_per_beat=self.midi.ticks_per_beat)

        for track in self.midi.tracks:
            copied = MidiTrack()
            for msg in track:
                copied.append(copy.copy(msg))
            new_mid.tracks.append(copied)

        for channel in used_channels:
            new_mid.tracks.append(self.create_channel_track(channel))

        return new_mid

class MidiDrumSplitter:
    DRUM_MAP = {
        "BassDrum": {35, 36, 41, 43, 45, 47, 48, 50},
        "SnareDrum": {37, 38, 39, 40},
        "Cymbal": {42, 44, 46, 49, 51, 52, 53, 54, 55, 56, 57, 58, 59},
        "Bongo": {60, 61, 62, 63, 64},
    }

    def __init__(self, midi: MidiFile):
        self.midi = midi

    @staticmethod
    def _track_display_name(track: MidiTrack, index: int) -> str:
        name = None
        for msg in track:
            if msg.is_meta and msg.type == "track_name":
                name = getattr(msg, "name", None)
                break
        if name:
            return f"{index} - {name}"
        return f"{index} - Track sem nome"

    def get_track_options(self) -> List[tuple[str, str]]:
        options = []
        for i, track in enumerate(self.midi.tracks):
            label = self._track_display_name(track, i)
            options.append((str(i), label))
        return options

    def get_present_groups(self, track_index: int) -> List[str]:
        source_track = self.midi.tracks[track_index]
        found_groups = []

        present_notes = set()
        for msg in source_track:
            if msg.type == "note_on" and getattr(msg, "velocity", 0) > 0:
                present_notes.add(msg.note)

        for group_name, allowed_notes in self.DRUM_MAP.items():
            if present_notes.intersection(allowed_notes):
                found_groups.append(group_name)

        return found_groups

    def create_drum_track(
        self,
        track_index: int,
        group_name: str,
        allowed_notes: Set[int],
    ) -> Optional[MidiTrack]:
        source_track = self.midi.tracks[track_index]

        abs_time = 0
        events_by_time: Dict[int, List[object]] = defaultdict(list)
        has_any_note = False

        for msg in source_track:
            abs_time += msg.time

            if msg.is_meta and msg.type == "end_of_track":
                continue

            if msg.is_meta and msg.type in {"track_name", "instrument_name"}:
                continue

            if hasattr(msg, "note"):
                if (
                    msg.type == "note_on"
                    and getattr(msg, "velocity", 0) > 0
                    and msg.note in allowed_notes
                ):
                    has_any_note = True
                    events_by_time[abs_time].append(copy.copy(msg))
                elif (
                    msg.type == "note_off"
                    or (msg.type == "note_on" and getattr(msg, "velocity", 0) == 0)
                ) and msg.note in allowed_notes:
                    events_by_time[abs_time].append(copy.copy(msg))

            elif msg.is_meta and msg.type in {
                "set_tempo",
                "time_signature",
                "key_signature",
                "marker",
                "cue_marker",
                "lyrics",
            }:
                events_by_time[abs_time].append(copy.copy(msg))

        if not has_any_note:
            return None

        new_track = MidiTrack()
        out_events: List[tuple[int, object]] = [
            (0, MetaMessage("track_name", name=group_name, time=0)),
            (0, MetaMessage("instrument_name", name=group_name, time=0)),
        ]

        for t in sorted(events_by_time.keys()):
            for msg in events_by_time[t]:
                out_events.append((t, msg))

        previous_time = 0
        for event_time, msg in out_events:
            msg_copy = copy.copy(msg)
            msg_copy.time = event_time - previous_time
            new_track.append(msg_copy)
            previous_time = event_time

        new_track.append(MetaMessage("end_of_track", time=0))
        return new_track

    def build_output_midi(self, track_index: int) -> tuple[MidiFile, List[str]]:
        new_mid = MidiFile(type=1, ticks_per_beat=self.midi.ticks_per_beat)

        for track in self.midi.tracks:
            copied = MidiTrack()
            for msg in track:
                copied.append(copy.copy(msg))
            new_mid.tracks.append(copied)

        created_groups = []

        for group_name, allowed_notes in self.DRUM_MAP.items():
            new_track = self.create_drum_track(track_index, group_name, allowed_notes)
            if new_track is not None:
                new_mid.tracks.append(new_track)
                created_groups.append(group_name)

        return new_mid, created_groups

class MidiAppState:
    def __init__(self):
        self.input_path: Optional[Path] = None
        self.loaded_midi: Optional[MidiFile] = None
        self.processor: Optional[MidiChordRemover] = None
        self.output_midi: Optional[MidiFile] = None
        self.output_suffix: str = "saida"

class MidiAutoDrumSplitter:
    DRUM_MAP = {
        "BassDrum": {35, 36, 41, 43, 45, 47, 48, 50},
        "SnareDrum": {38, 39, 40},
        "Cymbal": {49, 57},
        "Bongo": {60, 61, 62, 63, 64},
    }

    CYMBAL_PRIORITY = [49, 57]

    def __init__(self, midi: MidiFile):
        self.midi = midi

    @staticmethod
    def _track_display_name(track: MidiTrack, index: int) -> str:
        name = None
        for msg in track:
            if msg.is_meta and msg.type == "track_name":
                name = getattr(msg, "name", None)
                break
        if name:
            return f"{index} - {name}"
        return f"{index} - Track sem nome"

    def get_track_options(self) -> List[tuple[str, str]]:
        options = []
        for i, track in enumerate(self.midi.tracks):
            label = self._track_display_name(track, i)
            options.append((str(i), label))
        return options

    def get_present_groups(self, track_index: int) -> List[str]:
        source_track = self.midi.tracks[track_index]
        present_notes = set()

        for msg in source_track:
            if msg.type == "note_on" and getattr(msg, "velocity", 0) > 0:
                present_notes.add(msg.note)

        found_groups = []
        for group_name, allowed_notes in self.DRUM_MAP.items():
            if present_notes.intersection(allowed_notes):
                found_groups.append(group_name)

        return found_groups

    def _extract_group_track(
        self,
        track_index: int,
        group_name: str,
        allowed_notes: Set[int],
    ) -> Optional[MidiTrack]:
        source_track = self.midi.tracks[track_index]

        abs_time = 0
        events_by_time: Dict[int, List[object]] = defaultdict(list)
        has_any_note = False

        for msg in source_track:
            abs_time += msg.time

            if msg.is_meta and msg.type == "end_of_track":
                continue

            if msg.is_meta and msg.type in {"track_name", "instrument_name"}:
                continue

            if hasattr(msg, "note"):
                is_note_on = msg.type == "note_on" and getattr(msg, "velocity", 0) > 0
                is_note_off = msg.type == "note_off" or (
                    msg.type == "note_on" and getattr(msg, "velocity", 0) == 0
                )

                if is_note_on and msg.note in allowed_notes:
                    copied = copy.copy(msg)
                    if hasattr(copied, "channel"):
                        copied.channel = 9
                    events_by_time[abs_time].append(copied)
                    has_any_note = True

                elif is_note_off and msg.note in allowed_notes:
                    copied = copy.copy(msg)
                    if hasattr(copied, "channel"):
                        copied.channel = 9
                    events_by_time[abs_time].append(copied)

            elif msg.is_meta and msg.type in {
                "set_tempo",
                "time_signature",
                "key_signature",
                "marker",
                "cue_marker",
                "lyrics",
            }:
                events_by_time[abs_time].append(copy.copy(msg))

        if not has_any_note:
            return None

        out_events: List[tuple[int, object]] = [
            (0, MetaMessage("track_name", name=group_name, time=0)),
            (0, MetaMessage("instrument_name", name=group_name, time=0)),
        ]

        for t in sorted(events_by_time.keys()):
            for msg in events_by_time[t]:
                out_events.append((t, msg))

        new_track = MidiTrack()
        previous_time = 0

        for event_time, msg in out_events:
            msg_copy = copy.copy(msg)
            msg_copy.time = event_time - previous_time
            new_track.append(msg_copy)
            previous_time = event_time

        new_track.append(MetaMessage("end_of_track", time=0))
        return new_track

    def _remove_chords_keep_highest(self, track: MidiTrack) -> MidiTrack:
        abs_time = 0
        note_ons_by_time: Dict[int, List[tuple[int, int]]] = defaultdict(list)

        for idx, msg in enumerate(track):
            abs_time += msg.time
            if msg.type == "note_on" and msg.velocity > 0:
                note_ons_by_time[abs_time].append((msg.note, idx))

        note_on_remove = set()

        for tempo, notes in note_ons_by_time.items():
            if len(notes) > 1:
                highest_note = max(note for note, _ in notes)
                for note, _ in notes:
                    if note != highest_note:
                        note_on_remove.add((tempo, note))

        if not note_on_remove:
            return track

        new_track = MidiTrack()
        abs_time = 0
        dt_acc = 0
        removed_notes = defaultdict(int)

        for msg in track:
            abs_time += msg.time
            dt_acc += msg.time

            if msg.type == "note_on" and msg.velocity > 0:
                key = (abs_time, msg.note)

                if key in note_on_remove:
                    removed_notes[msg.note] += 1
                    continue

                new_track.append(msg.copy(time=dt_acc))
                dt_acc = 0
                continue

            if msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0):
                if removed_notes[msg.note] > 0:
                    removed_notes[msg.note] -= 1
                    continue

                new_track.append(msg.copy(time=dt_acc))
                dt_acc = 0
                continue

            new_track.append(msg.copy(time=dt_acc))
            dt_acc = 0

        return new_track

    def _clean_cymbal_priority(self, track: MidiTrack) -> MidiTrack:
        abs_time = 0
        note_ons_by_time: Dict[int, List[tuple[int, int]]] = defaultdict(list)

        for idx, msg in enumerate(track):
            abs_time += msg.time
            if msg.type == "note_on" and msg.velocity > 0:
                note_ons_by_time[abs_time].append((msg.note, idx))

        note_on_remove_idx = set()

        for _, notes in note_ons_by_time.items():
            if len(notes) <= 1:
                continue

            played_notes = [note for note, _ in notes]

            keep_note = None
            for priority_note in self.CYMBAL_PRIORITY:
                if priority_note in played_notes:
                    keep_note = priority_note
                    break

            if keep_note is None:
                keep_note = max(played_notes)

            kept_one = False
            for note, idx in notes:
                if note == keep_note and not kept_one:
                    kept_one = True
                else:
                    note_on_remove_idx.add(idx)

        if not note_on_remove_idx:
            return track

        new_track = MidiTrack()
        dt_acc = 0
        removed_notes = defaultdict(int)

        for idx, msg in enumerate(track):
            dt_acc += msg.time

            if msg.type == "note_on" and msg.velocity > 0:
                if idx in note_on_remove_idx:
                    removed_notes[msg.note] += 1
                    continue

                new_track.append(msg.copy(time=dt_acc))
                dt_acc = 0
                continue

            if msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0):
                if removed_notes[msg.note] > 0:
                    removed_notes[msg.note] -= 1
                    continue

                new_track.append(msg.copy(time=dt_acc))
                dt_acc = 0
                continue

            new_track.append(msg.copy(time=dt_acc))
            dt_acc = 0

        return new_track

    def _transpose_bassdrum(self, track: MidiTrack) -> MidiTrack:
        new_track = MidiTrack()
        new_track.append(MetaMessage("track_name", name="BassDrum", time=0))
        new_track.append(MetaMessage("instrument_name", name="BassDrum", time=0))

        dt_acc = 0
        for msg in track:
            dt_acc += msg.time

            if msg.is_meta and msg.type in {"track_name", "instrument_name", "end_of_track"}:
                continue

            if msg.type in ("note_on", "note_off"):
                if msg.note == 35:
                    new_note = 59
                elif msg.note == 36:
                    new_note = 60
                else:
                    new_note = msg.note + 21

                new_track.append(msg.copy(note=max(0, min(127, new_note)), time=dt_acc))
                dt_acc = 0
            else:
                new_track.append(msg.copy(time=dt_acc))
                dt_acc = 0

        new_track.append(MetaMessage("end_of_track", time=0))
        return new_track

    def _transpose_snaredrum(self, track: MidiTrack) -> MidiTrack:
        note_map = {38: 68, 39: 84, 40: 68}

        new_track = MidiTrack()
        new_track.append(MetaMessage("track_name", name="SnareDrum", time=0))
        new_track.append(MetaMessage("instrument_name", name="SnareDrum", time=0))

        dt_acc = 0
        for msg in track:
            dt_acc += msg.time

            if msg.is_meta and msg.type in {"track_name", "instrument_name", "end_of_track"}:
                continue

            if msg.type in ("note_on", "note_off"):
                new_note = note_map.get(msg.note, msg.note)
                new_track.append(msg.copy(note=new_note, time=dt_acc))
                dt_acc = 0
            else:
                new_track.append(msg.copy(time=dt_acc))
                dt_acc = 0

        new_track.append(MetaMessage("end_of_track", time=0))
        return new_track

    def _transpose_cymbal(self, track: MidiTrack) -> MidiTrack:
        note_map = {49: 78, 57: 81}

        new_track = MidiTrack()
        new_track.append(MetaMessage("track_name", name="Cymbal", time=0))
        new_track.append(MetaMessage("instrument_name", name="Cymbal", time=0))

        dt_acc = 0
        for msg in track:
            dt_acc += msg.time

            if msg.is_meta and msg.type in {"track_name", "instrument_name", "end_of_track"}:
                continue

            if msg.type in ("note_on", "note_off"):
                new_note = note_map.get(msg.note, msg.note)
                new_track.append(msg.copy(note=new_note, time=dt_acc))
                dt_acc = 0
            else:
                new_track.append(msg.copy(time=dt_acc))
                dt_acc = 0

        new_track.append(MetaMessage("end_of_track", time=0))
        return new_track

    def _transpose_bongo(self, track: MidiTrack) -> MidiTrack:
        new_track = MidiTrack()
        new_track.append(MetaMessage("track_name", name="Bongo", time=0))
        new_track.append(MetaMessage("instrument_name", name="Bongo", time=0))

        dt_acc = 0
        for msg in track:
            dt_acc += msg.time

            if msg.is_meta and msg.type in {"track_name", "instrument_name", "end_of_track"}:
                continue

            if msg.type in ("note_on", "note_off"):
                new_note = max(0, min(127, msg.note + 10))
                new_track.append(msg.copy(note=new_note, time=dt_acc))
                dt_acc = 0
            else:
                new_track.append(msg.copy(time=dt_acc))
                dt_acc = 0

        new_track.append(MetaMessage("end_of_track", time=0))
        return new_track

    def _process_group_track(self, group_name: str, track: MidiTrack) -> MidiTrack:
        if group_name == "BassDrum":
            cleaned = self._remove_chords_keep_highest(track)
            return self._transpose_bassdrum(cleaned)

        if group_name == "SnareDrum":
            cleaned = self._remove_chords_keep_highest(track)
            return self._transpose_snaredrum(cleaned)

        if group_name == "Cymbal":
            cleaned = self._clean_cymbal_priority(track)
            return self._transpose_cymbal(cleaned)

        if group_name == "Bongo":
            cleaned = self._remove_chords_keep_highest(track)
            return self._transpose_bongo(cleaned)

        return track

    def build_output_midi(self, track_index: int) -> tuple[MidiFile, List[str]]:
        new_mid = MidiFile(type=1, ticks_per_beat=self.midi.ticks_per_beat)

        for track in self.midi.tracks:
            copied = MidiTrack()
            for msg in track:
                copied.append(copy.copy(msg))
            new_mid.tracks.append(copied)

        created_groups = []

        for group_name, allowed_notes in self.DRUM_MAP.items():
            extracted_track = self._extract_group_track(track_index, group_name, allowed_notes)
            if extracted_track is None:
                continue

            processed_track = self._process_group_track(group_name, extracted_track)
            new_mid.tracks.append(processed_track)
            created_groups.append(group_name)

        return new_mid, created_groups

def main(page: ft.Page):
    page.title = "BardToBard"
    page.window_width = 980
    page.window_height = 720
    page.padding = 20
    page.theme_mode = ft.ThemeMode.DARK
    page.scroll = ft.ScrollMode.AUTO

    state = MidiAppState()

    status_text = ft.Text("Selecione um arquivo MIDI para começar.", size=14)
    selected_file_text = ft.Text("Nenhum arquivo selecionado.")
    processed_text = ft.Text("")

    track_dropdown = ft.Dropdown(
        label="Track",
        width=520,
        options=[],
        disabled=True,
    )

    max_notes_dropdown = ft.Dropdown(
        label="Máximo de notas simultâneas",
        width=280,
        value="1",
        options=[
            ft.dropdown.Option("1", "1"),
            ft.dropdown.Option("2", "2"),
            ft.dropdown.Option("3", "3"),
        ],
    )

    save_chords_button = ft.Button(
        content="Salvar modificações",
        icon=ft.Icons.SAVE,
        disabled=True,
    )

    channels_status_text = ft.Text("Selecione um arquivo MIDI para separar por channels.", size=14)
    channels_selected_file_text = ft.Text("Nenhum arquivo selecionado.")
    channels_result_text = ft.Text("")
    channels_found_text = ft.Text("")

    save_channels_button = ft.Button(
        content="Salvar modificações",
        icon=ft.Icons.SAVE,
        disabled=True,
    )

    drums_status_text = ft.Text("Selecione um arquivo MIDI para dividir a bateria.", size=14)
    drums_selected_file_text = ft.Text("Nenhum arquivo selecionado.")
    drums_result_text = ft.Text("")
    drums_found_text = ft.Text("")

    save_drums_button = ft.Button(
        content="Salvar modificações",
        icon=ft.Icons.SAVE,
        disabled=True,
    )
    
    drums_track_dropdown = ft.Dropdown(
        label="Track da bateria",
        width=520,
        options=[],
        disabled=True,
    )

    voices_status_text = ft.Text("Selecione um arquivo MIDI para dividir vozes.", size=14)
    voices_selected_file_text = ft.Text("Nenhum arquivo selecionado.")
    voices_result_text = ft.Text("")

    voices_track_dropdown = ft.Dropdown(
        label="Track",
        width=520,
        options=[],
        disabled=True,
    )

    voices_count_dropdown = ft.Dropdown(
        label="Quantidade de tracks a criar",
        width=280,
        value="3",
        options=[
            ft.dropdown.Option("2", "2"),
            ft.dropdown.Option("3", "3"),
            ft.dropdown.Option("4", "4"),
            ft.dropdown.Option("5", "5"),
            ft.dropdown.Option("6", "6"),
        ],
    )

    save_voices_button = ft.Button(
        content="Salvar modificações",
        icon=ft.Icons.SAVE,
        disabled=True,
    )

    drums_auto_status_text = ft.Text("Selecione um arquivo MIDI para divisão automática de bateria.", size=14)
    drums_auto_selected_file_text = ft.Text("Nenhum arquivo selecionado.")
    drums_auto_result_text = ft.Text("")
    drums_auto_found_text = ft.Text("")

    save_drums_auto_button = ft.Button(
        content="Salvar modificações",
        icon=ft.Icons.SAVE,
        disabled=True,
    )

    drums_auto_track_dropdown = ft.Dropdown(
        label="Track da bateria",
        width=520,
        options=[],
        disabled=True,
    )

    bend_status_text = ft.Text("Selecione um arquivo MIDI para converter pitch bend em notas reais.", size=14)
    bend_selected_file_text = ft.Text("Nenhum arquivo selecionado.")
    bend_result_text = ft.Text("")

    bend_track_dropdown = ft.Dropdown(
        label="Track",
        width=520,
        options=[],
        disabled=True,
    )

    bend_range_field = ft.TextField(
        label="Range (2 = padrão | 12 = guitarra)",
        width=280,
        value="2",
    )

    save_bend_button = ft.Button(
        content="Salvar modificações",
        icon=ft.Icons.SAVE,
        disabled=True,
    )

    preview_status_text = ft.Text("Selecione um MIDI para ouvir um preview.", size=14)
    preview_selected_file_text = ft.Text("Nenhum arquivo selecionado.")
    preview_volume_text = ft.Text("Volume: 0.6")

    preview_volume_slider = ft.Slider(
        min=0.0,
        max=2.0,
        value=0.6,
        divisions=20,
        width=350,
    )
    preview_track_checks = ft.GridView(
        runs_count=5,
        max_extent=250,
        child_aspect_ratio=6,
        spacing=4,
        run_spacing=3,
        height=200,
    )

    mark_all_preview_tracks_button = ft.ElevatedButton(
        "Marcar todas",
        icon=ft.Icons.CHECK_BOX,
    )

    unmark_all_preview_tracks_button = ft.ElevatedButton(
        "Desmarcar todas",
        icon=ft.Icons.CHECK_BOX_OUTLINE_BLANK,
    )
    preview_result_text = ft.Text("")
    preview_last_midi_path: Dict[str, Optional[Path]] = {"path": None}
    preview_player = MidiBard2LivePlayer()
    def on_preview_volume_change(e):
        value = round(float(e.control.value), 1)

        preview_volume_text.value = f"Volume: {value}"
        preview_player.set_volume(value)

        page.update()


    preview_volume_slider.on_change = on_preview_volume_change
    preview_player.volume_slider = preview_volume_slider

    build_preview_button = ft.Button(
        content="Gerar preview",
        icon=ft.Icons.HEARING,
        disabled=True,
    )

    save_preview_button = ft.Button(
        content="Salvar MIDI de preview",
        icon=ft.Icons.SAVE,
        disabled=True,
    )

    def show_voices_message(text: str, color: Optional[str] = None):
        voices_status_text.value = text
        voices_status_text.color = color
        page.update()

    def refresh_voices_track_options():
        if not state.loaded_midi:
            voices_track_dropdown.options = []
            voices_track_dropdown.value = None
            voices_track_dropdown.disabled = True
            return

        splitter = MidiVoiceSplitter(state.loaded_midi)
        options = []

        for key, label in splitter.get_track_options():
            options.append(ft.dropdown.Option(key=key, text=label))

        voices_track_dropdown.options = options
        voices_track_dropdown.value = options[0].key if options else None
        voices_track_dropdown.disabled = not bool(options)

    def set_output_ready(ready: bool, suffix: str = "saida"):
        state.output_suffix = suffix
        save_chords_button.disabled = not ready
        save_channels_button.disabled = not ready
        save_drums_button.disabled = not ready
        save_voices_button.disabled = not ready
        save_drums_auto_button.disabled = not ready
        save_bend_button.disabled = not ready

    def reset_output():
        state.output_midi = None
        set_output_ready(False, "saida")

    def refresh_drums_track_options():
        if not state.loaded_midi:
            drums_track_dropdown.options = []
            drums_track_dropdown.value = None
            drums_track_dropdown.disabled = True
            return

        splitter = MidiDrumSplitter(state.loaded_midi)
        options = []

        for key, label in splitter.get_track_options():
            options.append(ft.dropdown.Option(key=key, text=label))

        drums_track_dropdown.options = options
        drums_track_dropdown.value = options[0].key if options else None
        drums_track_dropdown.disabled = not bool(options)
    
    def refresh_drums_auto_track_options():
        if not state.loaded_midi:
            drums_auto_track_dropdown.options = []
            drums_auto_track_dropdown.value = None
            drums_auto_track_dropdown.disabled = True
            return

        splitter = MidiAutoDrumSplitter(state.loaded_midi)
        options = []

        for key, label in splitter.get_track_options():
            options.append(ft.dropdown.Option(key=key, text=label))

        drums_auto_track_dropdown.options = options
        drums_auto_track_dropdown.value = options[0].key if options else None
        drums_auto_track_dropdown.disabled = not bool(options)

    def refresh_track_options():
        if not state.loaded_midi or not state.processor:
            track_dropdown.options = []
            track_dropdown.value = None
            track_dropdown.disabled = True
            return

        options = []

        for key, label in state.processor.get_track_options():
            options.append(ft.dropdown.Option(key=key, text=label))

        track_dropdown.options = options
        track_dropdown.value = options[0].key if options else None
        track_dropdown.disabled = not bool(options)

    def show_message(text: str, color: Optional[str] = None):
        status_text.value = text
        status_text.color = color
        page.update()

    def show_channels_message(text: str, color: Optional[str] = None):
        channels_status_text.value = text
        channels_status_text.color = color
        page.update()
        
    def show_drums_message(text: str, color: Optional[str] = None):
        drums_status_text.value = text
        drums_status_text.color = color
        page.update()

    def show_drums_auto_message(text: str, color: Optional[str] = None):
        drums_auto_status_text.value = text
        drums_auto_status_text.color = color
        page.update()

    def process_chords(_=None):
        if not state.processor or track_dropdown.value is None:
            show_message("Carregue um MIDI e selecione uma track.", "red")
            return

        try:
            track_index = int(track_dropdown.value)
            max_notes = int(max_notes_dropdown.value or "1")
            state.output_midi = state.processor.build_output_midi(track_index, max_notes)
            state.output_suffix = "sem_acordes"

            processed_text.value = (
                f"Nova track criada com sucesso a partir da track {track_index}, "
                f"limitando para até {max_notes} nota(s) simultânea(s)."
            )

            set_output_ready(True, "sem_acordes")
            show_message("Processamento concluído. Agora você já pode salvar.", "green")
            page.update()

        except Exception as exc:
            processed_text.value = ""
            reset_output()
            show_message(f"Erro ao processar MIDI: {exc}", "red")

    def show_bend_message(text: str, color: Optional[str] = None):
        bend_status_text.value = text
        bend_status_text.color = color
        page.update()

    def show_preview_message(text: str, color: Optional[str] = None):
        def update_ui():
            preview_status_text.value = text
            preview_status_text.color = color
            page.update()

        try:
            page.run_thread(update_ui)
        except Exception:
            update_ui()

    preview_player.status_callback = show_preview_message

    async def open_preview_midi_file(_):
        try:
            preview_player.stop()
            files = await ft.FilePicker().pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["mid", "midi"],
            )

            if not files:
                show_preview_message("Seleção de arquivo cancelada.")
                return

            file_path = Path(files[0].path)
            midi = load_midi_safe(file_path)

            preview_track_checks.controls.clear()

            for i, track in enumerate(midi.tracks):
                name = MidiBard2PreviewBuilder._track_name(track, i)

                has_notes = any(
                    msg.type == "note_on"
                    and getattr(msg, "velocity", 0) > 0
                    for msg in track
                )

                if not has_notes:
                    continue

                preview_track_checks.controls.append(
                    ft.Checkbox(
                        label=f"{i} - {name}",
                        value=True,
                        data=i,
                    )
                )

            state.input_path = file_path
            state.loaded_midi = midi
            state.processor = None
            reset_output()

            preview_selected_file_text.value = f"Arquivo: {file_path}"
            preview_result_text.value = ""
            preview_last_midi_path["path"] = None
            play_preview_button.disabled = True
            pause_preview_button.disabled = True
            stop_preview_button.disabled = True
            build_preview_button.disabled = False
            save_preview_button.disabled = True
            show_preview_message("MIDI carregado com sucesso.", "green")
            page.update()

        except Exception as exc:
            state.input_path = None
            state.loaded_midi = None
            state.processor = None
            reset_output()
            preview_selected_file_text.value = "Nenhum arquivo selecionado."
            preview_result_text.value = ""
            preview_last_midi_path["path"] = None
            play_preview_button.disabled = True
            pause_preview_button.disabled = True
            stop_preview_button.disabled = True
            build_preview_button.disabled = True
            save_preview_button.disabled = True
            show_preview_message(f"Erro ao abrir MIDI: {exc}", "red")

    def build_midibard2_preview(_=None):
        if not state.loaded_midi:
            show_preview_message("Carregue um MIDI primeiro.", "red")
            return

        try:
            builder = MidiBard2PreviewBuilder(state.loaded_midi)
            preview_midi, report = builder.build_preview_midi()

            if len(preview_midi.tracks) <= 1:
                show_preview_message("Nenhuma track com notas foi encontrada.", "red")
                return

            state.output_midi = preview_midi
            set_output_ready(True, "midibard2_preview")
            save_preview_button.disabled = False

            temp_dir = Path(tempfile.gettempdir()) / "bard_to_bard_preview"
            temp_dir.mkdir(parents=True, exist_ok=True)
            midi_path = temp_dir / "midibard2_preview.mid"
            preview_midi.save(midi_path)
            preview_last_midi_path["path"] = midi_path
            play_preview_button.disabled = False
            pause_preview_button.disabled = False
            stop_preview_button.disabled = False

            sf2_path = get_default_ff14_sf2_path()
            sf2_warning = "" if sf2_path else "\n\nSoundFont FF14-c3c6.sf2 não encontrado."

            preview_result_text.value = (
                "\n".join(report[:80])
                + ("\n..." if len(report) > 80 else "")
                + sf2_warning
            )

            show_preview_message("Preview criado.", "green" if sf2_path else "orange")
            page.update()

        except Exception as exc:
            preview_result_text.value = ""
            reset_output()
            save_preview_button.disabled = True
            play_preview_button.disabled = True
            pause_preview_button.disabled = True
            stop_preview_button.disabled = True
            show_preview_message(f"Erro ao gerar preview: {exc}", "red")

    def play_preview_live(_=None):
        if preview_player.is_playing:
            if preview_player.is_paused:
                preview_player.pause_or_resume()
            else:
                show_preview_message("O preview já está tocando.", "orange")
            return

        midi_to_play = preview_last_midi_path.get("path")
        if not midi_to_play or not midi_to_play.exists():
            show_preview_message("Gere o preview primeiro.", "red")
            return

        selected_tracks = {
            cb.data
            for cb in preview_track_checks.controls
            if cb.value
        }

        if not selected_tracks:
            show_preview_message("Marque pelo menos uma track para tocar.", "red")
            return

        sf2_path = get_default_ff14_sf2_path()
        if not sf2_path:
            show_preview_message("SoundFont FF14-c3c6.sf2 não encontrado.", "red")
            return
        preview_player.set_selected_tracks(selected_tracks)
        preview_player.start(midi_to_play, sf2_path, selected_tracks)
        preview_player.start(midi_to_play, sf2_path, selected_tracks)

    def pause_preview_live(_=None):
        selected_tracks = {
            cb.data
            for cb in preview_track_checks.controls
            if cb.value
        }

        if not selected_tracks:
            show_preview_message("Marque pelo menos uma track para tocar.", "red")
            return

        preview_player.set_selected_tracks(selected_tracks)

        preview_player.pause_or_resume()

    def stop_preview_live(_=None):
        preview_player.stop()
        show_preview_message("Preview parado.", "orange")

    async def save_preview_midi_file(_):
        if not state.output_midi:
            show_preview_message("Gere o preview primeiro antes de salvar.", "red")
            return

        try:
            default_name = "saida_midibard2_preview.mid"
            if state.input_path:
                default_name = f"{state.input_path.stem}_midibard2_preview.mid"

            save_path = await ft.FilePicker().save_file(
                file_name=default_name,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["mid", "midi"],
            )

            if not save_path:
                show_preview_message("Salvamento cancelado.")
                return

            output_path = Path(save_path)
            if output_path.suffix.lower() not in {".mid", ".midi"}:
                output_path = output_path.with_suffix(".mid")

            state.output_midi.save(output_path)
            show_preview_message(f"Arquivo salvo em: {output_path}", "green")

        except Exception as exc:
            show_preview_message(f"Erro ao salvar arquivo: {exc}", "red")

    play_preview_button = ft.Button(
        content="Play",
        icon=ft.Icons.PLAY_ARROW,
        disabled=True,
        on_click=play_preview_live,
    )

    pause_preview_button = ft.Button(
        content="Pausar / Continuar",
        icon=ft.Icons.PAUSE,
        disabled=True,
        on_click=pause_preview_live,
    )

    stop_preview_button = ft.Button(
        content="Stop",
        icon=ft.Icons.STOP,
        disabled=True,
        on_click=stop_preview_live,
    )

    def mark_all_preview_tracks(_):
        for cb in preview_track_checks.controls:
            cb.value = True
        page.update()


    def unmark_all_preview_tracks(_):
        for cb in preview_track_checks.controls:
            cb.value = False
        page.update()


    mark_all_preview_tracks_button.on_click = mark_all_preview_tracks
    unmark_all_preview_tracks_button.on_click = unmark_all_preview_tracks

    build_preview_button.on_click = build_midibard2_preview
    save_preview_button.on_click = save_preview_midi_file

    def refresh_bend_track_options():
        if not state.loaded_midi:
            bend_track_dropdown.options = []
            bend_track_dropdown.value = None
            bend_track_dropdown.disabled = True
            bend_range_field.value = "2"
            return

        converter = MidiPitchBendConverter(state.loaded_midi)
        options = []

        for key, label in converter.get_track_options():
            options.append(ft.dropdown.Option(key=key, text=label))

        bend_track_dropdown.options = options
        bend_track_dropdown.value = options[0].key if options else None
        bend_track_dropdown.disabled = not bool(options)

        if options:
            suggested = converter.suggest_range(int(bend_track_dropdown.value))
            bend_range_field.value = str(suggested)

    def on_bend_track_change(_):
        if not state.loaded_midi or bend_track_dropdown.value is None:
            return

        converter = MidiPitchBendConverter(state.loaded_midi)
        suggested = converter.suggest_range(int(bend_track_dropdown.value))
        bend_range_field.value = str(suggested)
        page.update()
    
    bend_track_dropdown.on_change = on_bend_track_change

    async def open_bend_midi_file(_):
        try:
            files = await ft.FilePicker().pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["mid", "midi"],
            )

            if not files:
                show_bend_message("Seleção de arquivo cancelada.")
                return

            file_path = Path(files[0].path)
            midi = load_midi_safe(file_path)

            state.input_path = file_path
            state.loaded_midi = midi
            state.processor = None
            reset_output()

            bend_selected_file_text.value = f"Arquivo: {file_path}"
            bend_result_text.value = ""

            refresh_bend_track_options()
            show_bend_message("MIDI carregado com sucesso.", "green")
            page.update()

        except Exception as exc:
            state.input_path = None
            state.loaded_midi = None
            state.processor = None
            reset_output()

            bend_selected_file_text.value = "Nenhum arquivo selecionado."
            bend_result_text.value = ""
            refresh_bend_track_options()
            show_bend_message(f"Erro ao abrir MIDI: {exc}", "red")

    def process_bend(_=None):
        if not state.loaded_midi or bend_track_dropdown.value is None:
            show_bend_message("Carregue um MIDI e selecione uma track.", "red")
            return

        try:
            track_index = int(bend_track_dropdown.value)

            raw_range = (bend_range_field.value or "2").strip().replace(",", ".")
            semitone_range = float(raw_range)

            if semitone_range <= 0:
                show_bend_message("O range do pitch bend precisa ser maior que zero.", "red")
                return

            converter = MidiPitchBendConverter(state.loaded_midi)
            suggested = converter.suggest_range(track_index)

            has_bend = converter.track_has_pitch_bend(track_index)

            state.output_midi = converter.build_output_midi(track_index, semitone_range)
            set_output_ready(True, "no_bend")

            source_name = converter._get_source_track_name(track_index)
            created_name = f"{source_name}_no_bend"

            if not has_bend:
                bend_result_text.value = (
                    f"Nova track criada com sucesso: {created_name} | "
                    f"Obs.: a track original não possui eventos de pitch bend."
                )
                show_bend_message("Processamento concluído. Agora você já pode salvar.", "orange")
            else:
                extra = ""
                if suggested != int(round(semitone_range)):
                    extra = f" | Sugestão automática detectada: {suggested}"
                bend_result_text.value = (
                    f"Nova track criada com sucesso: {created_name} | "
                    f"Range usado: {semitone_range:g}{extra}"
                )
                show_bend_message("Processamento concluído. Agora você já pode salvar.", "green")

            page.update()

        except ValueError:
            bend_result_text.value = ""
            reset_output()
            show_bend_message("Digite um range válido. Exemplo: 2, 12 ou 24.", "red")
        except Exception as exc:
            bend_result_text.value = ""
            reset_output()
            show_bend_message(f"Erro ao converter pitch bend: {exc}", "red")

    async def save_bend_midi_file(_):
        if not state.output_midi:
            show_bend_message("Processe primeiro antes de salvar.", "red")
            return

        try:
            default_name = "saida_no_bend.mid"
            if state.input_path:
                default_name = f"{state.input_path.stem}_{state.output_suffix}.mid"

            save_path = await ft.FilePicker().save_file(
                file_name=default_name,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["mid", "midi"],
            )

            if not save_path:
                show_bend_message("Salvamento cancelado.")
                return

            output_path = Path(save_path)
            if output_path.suffix.lower() not in {".mid", ".midi"}:
                output_path = output_path.with_suffix(".mid")

            state.output_midi.save(output_path)
            show_bend_message(f"Arquivo salvo em: {output_path}", "green")

        except Exception as exc:
            show_bend_message(f"Erro ao salvar arquivo: {exc}", "red")

    save_bend_button.on_click = save_bend_midi_file

    async def open_midi_file(_):
        try:
            files = await ft.FilePicker().pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["mid", "midi"],
            )

            if not files:
                show_message("Seleção de arquivo cancelada.")
                return

            file_path = Path(files[0].path)
            midi = load_midi_safe(file_path)

            state.input_path = file_path
            state.loaded_midi = midi
            state.processor = MidiChordRemover(midi)
            reset_output()

            selected_file_text.value = f"Arquivo: {file_path}"
            processed_text.value = ""
            refresh_track_options()
            show_message("MIDI carregado com sucesso.", "green")
            page.update()

        except Exception as exc:
            state.input_path = None
            state.loaded_midi = None
            state.processor = None
            reset_output()
            selected_file_text.value = "Nenhum arquivo selecionado."
            processed_text.value = ""
            refresh_track_options()
            show_message(f"Erro ao abrir MIDI: {exc}", "red")

    async def save_chords_midi_file(_):
        if not state.output_midi:
            show_message("Processe primeiro antes de salvar.", "red")
            return

        try:
            default_name = "saida_sem_acordes.mid"
            if state.input_path:
                default_name = f"{state.input_path.stem}_{state.output_suffix}.mid"

            save_path = await ft.FilePicker().save_file(
                file_name=default_name,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["mid", "midi"],
            )

            if not save_path:
                show_message("Salvamento cancelado.")
                return

            output_path = Path(save_path)
            if output_path.suffix.lower() not in {".mid", ".midi"}:
                output_path = output_path.with_suffix(".mid")

            state.output_midi.save(output_path)
            show_message(f"Arquivo salvo em: {output_path}", "green")

        except Exception as exc:
            show_message(f"Erro ao salvar arquivo: {exc}", "red")

    save_chords_button.on_click = save_chords_midi_file

    async def open_channels_midi_file(_):
        try:
            files = await ft.FilePicker().pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["mid", "midi"],
            )

            if not files:
                show_channels_message("Seleção de arquivo cancelada.")
                return

            file_path = Path(files[0].path)
            midi = load_midi_safe(file_path)

            state.input_path = file_path
            state.loaded_midi = midi
            state.processor = None
            reset_output()

            splitter = MidiChannelSplitter(midi)
            descriptions = splitter.get_channel_descriptions()

            channels_selected_file_text.value = f"Arquivo: {file_path}"
            channels_result_text.value = ""
            channels_found_text.value = (
                "Channels com notas encontrados: "
                + (" | ".join(descriptions) if descriptions else "nenhum")
            )

            show_channels_message("MIDI carregado com sucesso.", "green")
            page.update()

        except Exception as exc:
            state.input_path = None
            state.loaded_midi = None
            state.processor = None
            reset_output()
            channels_selected_file_text.value = "Nenhum arquivo selecionado."
            channels_result_text.value = ""
            channels_found_text.value = ""
            show_channels_message(f"Erro ao abrir MIDI: {exc}", "red")

    async def open_drums_auto_midi_file(_):
        try:
            files = await ft.FilePicker().pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["mid", "midi"],
            )

            if not files:
                show_drums_auto_message("Seleção de arquivo cancelada.")
                return

            file_path = Path(files[0].path)
            midi = load_midi_safe(file_path)

            state.input_path = file_path
            state.loaded_midi = midi
            state.processor = None
            reset_output()

            drums_auto_selected_file_text.value = f"Arquivo: {file_path}"
            drums_auto_result_text.value = ""
            drums_auto_found_text.value = ""

            refresh_drums_auto_track_options()
            show_drums_auto_message("MIDI carregado com sucesso.", "green")
            page.update()

        except Exception as exc:
            state.input_path = None
            state.loaded_midi = None
            state.processor = None
            reset_output()

            drums_auto_selected_file_text.value = "Nenhum arquivo selecionado."
            drums_auto_result_text.value = ""
            drums_auto_found_text.value = ""
            refresh_drums_auto_track_options()
            show_drums_auto_message(f"Erro ao abrir MIDI: {exc}", "red")

    def process_channels(_=None):
        if not state.loaded_midi:
            show_channels_message("Carregue um MIDI primeiro.", "red")
            return

        try:
            splitter = MidiChannelSplitter(state.loaded_midi)
            used_channels = splitter.get_used_channels()

            if not used_channels:
                channels_result_text.value = ""
                reset_output()
                show_channels_message("Nenhum channel com notas foi encontrado.", "red")
                page.update()
                return

            state.output_midi = splitter.build_output_midi()
            set_output_ready(True, "por_channels")

            created_tracks = [
                splitter.get_final_instrument_name(ch)
                for ch in used_channels
            ]

            channels_result_text.value = (
                f"Foram criadas {len(used_channels)} nova(s) track(s): "
                + " | ".join(created_tracks)
            )

            show_channels_message("Processamento concluído. Agora você já pode salvar.", "green")
            page.update()

        except Exception as exc:
            channels_result_text.value = ""
            reset_output()
            show_channels_message(f"Erro ao separar channels: {exc}", "red")

    def process_drums_auto(_=None):
        if not state.loaded_midi or drums_auto_track_dropdown.value is None:
            show_drums_auto_message("Carregue um MIDI e selecione uma track.", "red")
            return

        try:
            track_index = int(drums_auto_track_dropdown.value)
            splitter = MidiAutoDrumSplitter(state.loaded_midi)

            state.output_midi, created_groups = splitter.build_output_midi(track_index)

            if not created_groups:
                drums_auto_result_text.value = ""
                drums_auto_found_text.value = ""
                reset_output()
                show_drums_auto_message(
                    "Nenhuma nota mapeada de bateria foi encontrada na track selecionada.",
                    "red",
                )
                page.update()
                return

            drums_auto_found_text.value = "Tracks que serão criadas: " + " | ".join(created_groups)
            drums_auto_result_text.value = (
                f"Foram criadas {len(created_groups)} nova(s) track(s): "
                + " | ".join(created_groups)
            )

            set_output_ready(True, "drums_auto")
            show_drums_auto_message("Processamento concluído. Agora você já pode salvar.", "green")
            page.update()

        except Exception as exc:
            drums_auto_result_text.value = ""
            drums_auto_found_text.value = ""
            reset_output()
            show_drums_auto_message(f"Erro ao dividir bateria automaticamente: {exc}", "red")

    async def save_drums_auto_midi_file(_):
        if not state.output_midi:
            show_drums_auto_message("Processe primeiro antes de salvar.", "red")
            return

        try:
            default_name = "saida_drums_auto.mid"
            if state.input_path:
                default_name = f"{state.input_path.stem}_{state.output_suffix}.mid"

            save_path = await ft.FilePicker().save_file(
                file_name=default_name,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["mid", "midi"],
            )

            if not save_path:
                show_drums_auto_message("Salvamento cancelado.")
                return

            output_path = Path(save_path)
            if output_path.suffix.lower() not in {".mid", ".midi"}:
                output_path = output_path.with_suffix(".mid")

            state.output_midi.save(output_path)
            show_drums_auto_message(f"Arquivo salvo em: {output_path}", "green")

        except Exception as exc:
            show_drums_auto_message(f"Erro ao salvar arquivo: {exc}", "red")

    save_drums_auto_button.on_click = save_drums_auto_midi_file


    async def save_channels_midi_file(_):
        if not state.output_midi:
            show_channels_message("Processe primeiro antes de salvar.", "red")
            return

        try:
            default_name = "saida_por_channels.mid"
            if state.input_path:
                default_name = f"{state.input_path.stem}_{state.output_suffix}.mid"

            save_path = await ft.FilePicker().save_file(
                file_name=default_name,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["mid", "midi"],
            )

            if not save_path:
                show_channels_message("Salvamento cancelado.")
                return

            output_path = Path(save_path)
            if output_path.suffix.lower() not in {".mid", ".midi"}:
                output_path = output_path.with_suffix(".mid")

            state.output_midi.save(output_path)
            show_channels_message(f"Arquivo salvo em: {output_path}", "green")

        except Exception as exc:
            show_channels_message(f"Erro ao salvar arquivo: {exc}", "red")

    save_channels_button.on_click = save_channels_midi_file

    async def open_drums_midi_file(_):
        try:
            files = await ft.FilePicker().pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["mid", "midi"],
            )

            if not files:
                show_drums_message("Seleção de arquivo cancelada.")
                return

            file_path = Path(files[0].path)
            midi = load_midi_safe(file_path)

            state.input_path = file_path
            state.loaded_midi = midi
            state.processor = None
            reset_output()

            drums_selected_file_text.value = f"Arquivo: {file_path}"
            drums_result_text.value = ""
            drums_found_text.value = ""

            refresh_drums_track_options()
            show_drums_message("MIDI carregado com sucesso.", "green")
            page.update()

        except Exception as exc:
            state.input_path = None
            state.loaded_midi = None
            state.processor = None
            reset_output()

            drums_selected_file_text.value = "Nenhum arquivo selecionado."
            drums_result_text.value = ""
            drums_found_text.value = ""
            refresh_drums_track_options()
            show_drums_message(f"Erro ao abrir MIDI: {exc}", "red")

    def process_drums(_=None):
        if not state.loaded_midi or drums_track_dropdown.value is None:
            show_drums_message("Carregue um MIDI e selecione uma track.", "red")
            return

        try:
            track_index = int(drums_track_dropdown.value)
            splitter = MidiDrumSplitter(state.loaded_midi)

            state.output_midi, created_groups = splitter.build_output_midi(track_index)

            if not created_groups:
                drums_result_text.value = ""
                drums_found_text.value = ""
                reset_output()
                show_drums_message("Nenhuma nota de bateria mapeada foi encontrada na track selecionada.", "red")
                page.update()
                return

            drums_found_text.value = "Tracks que serão criadas: " + " | ".join(created_groups)
            drums_result_text.value = (
                f"Foram criadas {len(created_groups)} nova(s) track(s): "
                + " | ".join(created_groups)
            )

            set_output_ready(True, "drums_divididos")
            show_drums_message("Processamento concluído. Agora você já pode salvar.", "green")
            page.update()

        except Exception as exc:
            drums_result_text.value = ""
            drums_found_text.value = ""
            reset_output()
            show_drums_message(f"Erro ao dividir bateria: {exc}", "red")

    async def save_drums_midi_file(_):
        if not state.output_midi:
            show_drums_message("Processe primeiro antes de salvar.", "red")
            return

        try:
            default_name = "saida_drums_divididos.mid"
            if state.input_path:
                default_name = f"{state.input_path.stem}_{state.output_suffix}.mid"

            save_path = await ft.FilePicker().save_file(
                file_name=default_name,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["mid", "midi"],
            )

            if not save_path:
                show_drums_message("Salvamento cancelado.")
                return

            output_path = Path(save_path)
            if output_path.suffix.lower() not in {".mid", ".midi"}:
                output_path = output_path.with_suffix(".mid")

            state.output_midi.save(output_path)
            show_drums_message(f"Arquivo salvo em: {output_path}", "green")

        except Exception as exc:
            show_drums_message(f"Erro ao salvar arquivo: {exc}", "red")

    async def open_voices_midi_file(_):
        try:
            files = await ft.FilePicker().pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["mid", "midi"],
            )

            if not files:
                show_voices_message("Seleção de arquivo cancelada.")
                return

            file_path = Path(files[0].path)
            midi = load_midi_safe(file_path)

            state.input_path = file_path
            state.loaded_midi = midi
            state.processor = None
            reset_output()

            voices_selected_file_text.value = f"Arquivo: {file_path}"
            voices_result_text.value = ""

            refresh_voices_track_options()
            show_voices_message("MIDI carregado com sucesso.", "green")
            page.update()

        except Exception as exc:
            state.input_path = None
            state.loaded_midi = None
            state.processor = None
            reset_output()

            voices_selected_file_text.value = "Nenhum arquivo selecionado."
            voices_result_text.value = ""
            refresh_voices_track_options()
            show_voices_message(f"Erro ao abrir MIDI: {exc}", "red")

    def process_voices(_=None):
        if not state.loaded_midi or voices_track_dropdown.value is None:
            show_voices_message("Carregue um MIDI e selecione uma track.", "red")
            return

        try:
            track_index = int(voices_track_dropdown.value)
            num_voices = int(voices_count_dropdown.value or "3")

            splitter = MidiVoiceSplitter(state.loaded_midi)
            state.output_midi = splitter.build_output_midi(track_index, num_voices)
            set_output_ready(True, "vozes_divididas")

            source_name = splitter._get_source_track_name(track_index)
            created_names = [f"{source_name} {i}" for i in range(1, num_voices + 1)]

            voices_result_text.value = (
                f"Foram criadas {num_voices} nova(s) track(s): "
                + " | ".join(created_names)
            )

            show_voices_message("Processamento concluído. Agora você já pode salvar.", "green")
            page.update()

        except Exception as exc:
            voices_result_text.value = ""
            reset_output()
            show_voices_message(f"Erro ao dividir vozes: {exc}", "red")

    async def save_voices_midi_file(_):
        if not state.output_midi:
            show_voices_message("Processe primeiro antes de salvar.", "red")
            return

        try:
            default_name = "saida_vozes_divididas.mid"
            if state.input_path:
                default_name = f"{state.input_path.stem}_{state.output_suffix}.mid"

            save_path = await ft.FilePicker().save_file(
                file_name=default_name,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["mid", "midi"],
            )

            if not save_path:
                show_voices_message("Salvamento cancelado.")
                return

            output_path = Path(save_path)
            if output_path.suffix.lower() not in {".mid", ".midi"}:
                output_path = output_path.with_suffix(".mid")

            state.output_midi.save(output_path)
            show_voices_message(f"Arquivo salvo em: {output_path}", "green")

        except Exception as exc:
            show_voices_message(f"Erro ao salvar arquivo: {exc}", "red")

    save_voices_button.on_click = save_voices_midi_file

    save_drums_button.on_click = save_drums_midi_file

    def go_home(_=None):
        preview_player.stop()
        asyncio.create_task(page.push_route("/"))

    def go_chords(_=None):
        asyncio.create_task(page.push_route("/acordes"))

    def go_channels(_=None):
        asyncio.create_task(page.push_route("/channels"))

    def go_drums(_=None):
        asyncio.create_task(page.push_route("/drums"))

    def go_voices(_=None):
        asyncio.create_task(page.push_route("/vozes"))

    def go_drums_auto(_=None):
        asyncio.create_task(page.push_route("/drums_auto"))

    def go_bend(_=None):
        asyncio.create_task(page.push_route("/pitch_bend"))

    def go_preview(_=None):
        asyncio.create_task(page.push_route("/midibard2_preview"))

    home_view = ft.View(
        route="/",
        controls=[
            ft.Row(
                [
                    ft.Text("BardToBard", size=30, weight=ft.FontWeight.BOLD),
                    ft.Container(expand=True),
                    ft.Row(
                        [
                            ft.Text("Ouvir Preview", size=18, weight=ft.FontWeight.BOLD),
                            ft.IconButton(
                                icon=ft.Icons.PLAY_CIRCLE,
                                icon_size=46,
                                tooltip="Ouvir Preview da Música",
                                on_click=go_preview,
                            ),
                        ],
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            ft.Text("Escolha uma função abaixo. Lembre-se de salvar em cada etapa."),
            ft.ResponsiveRow(
                controls=[
                    ft.Container(
                        col={"sm": 12, "md": 6},
                        height=180,
                        content=ft.Card(
                            content=ft.Container(
                                padding=20,
                                expand=True,
                                content=ft.Column(
                                    [
                                        ft.Text("AJUSTAR ACORDES", size=22, weight=ft.FontWeight.BOLD),
                                        ft.Text(
                                            "Remove ou simplifica acordes de uma track criando uma nova track e priorizando as notas mais agudas."
                                        ),
                                        ft.Container(expand=True),
                                        ft.Button(
                                            content="Abrir função",
                                            icon=ft.Icons.MUSIC_NOTE,
                                            on_click=go_chords,
                                        ),
                                    ],
                                    spacing=12,
                                ),
                            )
                        ),
                    ),
                    ft.Container(
                        col={"sm": 12, "md": 6},
                        height=180,
                        content=ft.Card(
                            content=ft.Container(
                                padding=20,
                                expand=True,
                                content=ft.Column(
                                    [
                                        ft.Text("GERADOR DE TRACKS", size=22, weight=ft.FontWeight.BOLD),
                                        ft.Text(
                                            "Cria novas tracks separadas por channel."
                                        ),
                                        ft.Container(expand=True),
                                        ft.Button(
                                            content="Abrir função",
                                            icon=ft.Icons.ALT_ROUTE,
                                            on_click=go_channels,
                                        ),
                                    ],
                                    spacing=12,
                                ),
                            )
                        ),
                    ),
                    ft.Container(
                        col={"sm": 12, "md": 6},
                        height=180,
                        content=ft.Card(
                            content=ft.Container(
                                padding=20,
                                expand=True,
                                content=ft.Column(
                                    [
                                        ft.Text("SEPARADOR DE BATERIA", size=22, weight=ft.FontWeight.BOLD),
                                        ft.Text(
                                            "Prepara a divisão das tracks de bateria em novas tracks separadas."
                                        ),
                                        ft.Container(expand=True),
                                        ft.Button(
                                            content="Abrir função",
                                            icon=ft.Icons.ALBUM,
                                            on_click=go_drums,
                                        ),
                                    ],
                                    spacing=12,
                                ),
                            )
                        ),
                    ),
                    ft.Container(
                        col={"sm": 12, "md": 6},
                        height=180,
                        content=ft.Card(
                            content=ft.Container(
                                padding=20,
                                expand=True,
                                content=ft.Column(
                                    [
                                        ft.Text("DIVISOR DE VOZES", size=22, weight=ft.FontWeight.BOLD),
                                        ft.Text(
                                            "Divide uma track com acordes em várias novas tracks, distribuindo as notas simultâneas da mais aguda para a mais grave."
                                        ),
                                        ft.Container(expand=True),
                                        ft.Button(
                                            content="Abrir função",
                                            icon=ft.Icons.LIBRARY_MUSIC,
                                            on_click=go_voices,
                                        ),
                                    ],
                                    spacing=12,
                                ),
                            )
                        ),
                    ),
                    ft.Container(
                        col={"sm": 12, "md": 6},
                        height=180,
                        content=ft.Card(
                            content=ft.Container(
                                padding=20,
                                expand=True,
                                content=ft.Column(
                                    [
                                        ft.Text("BATERIA AUTOMÁTICA", size=22, weight=ft.FontWeight.BOLD),
                                        ft.Text(
                                            "Cria BassDrum, SnareDrum, Cymbal e Bongo automaticamente."
                                        ),
                                        ft.Container(expand=True),
                                        ft.Button(
                                            content="Abrir função",
                                            icon=ft.Icons.DISC_FULL,
                                            on_click=go_drums_auto,
                                        ),
                                    ],
                                    spacing=12,
                                ),
                            )
                        ),
                    ),
                    ft.Container(
                        col={"sm": 12, "md": 6},
                        height=180,
                        content=ft.Card(
                            content=ft.Container(
                                padding=20,
                                expand=True,
                                content=ft.Column(
                                    [
                                        ft.Text("PITCH BEND", size=22, weight=ft.FontWeight.BOLD),
                                        ft.Text(
                                            "Converte o pitch bend de uma track em notas reais e cria uma nova track."
                                        ),
                                        ft.Container(expand=True),
                                        ft.Button(
                                            content="Abrir função",
                                            icon=ft.Icons.GRAPHIC_EQ,
                                            on_click=go_bend,
                                        ),
                                    ],
                                    spacing=12,
                                ),
                            )
                        ),
                    ),
                ]
            ),
        ],
    )

    chords_view = ft.View(
        route="/acordes",
        controls=[
            ft.Row(
                [
                    ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=go_home),
                    ft.Text("Função: AJUSTAR ACORDES", size=28, weight=ft.FontWeight.BOLD),
                ]
            ),
            ft.Text(
                "Escolha o arquivo MIDI, selecione a track, defina o número máximo de notas simultâneas e gere uma nova track filtrada."
            ),
            ft.Divider(),
            ft.Row(
                [
                    ft.Button(
                        content="Escolher arquivo MIDI",
                        icon=ft.Icons.UPLOAD_FILE,
                        on_click=open_midi_file,
                    ),
                    save_chords_button,
                ],
                wrap=True,
            ),
            selected_file_text,
            ft.Row([track_dropdown, max_notes_dropdown], wrap=True),
            ft.Button(
                content="Executar remoção de acordes",
                icon=ft.Icons.AUTO_FIX_HIGH,
                on_click=process_chords,
            ),
            processed_text,
            ft.Divider(),
            ft.Text("Status", size=18, weight=ft.FontWeight.BOLD),
            status_text,
        ],
    )

    channels_view = ft.View(
        route="/channels",
        controls=[
            ft.Row(
                [
                    ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=go_home),
                    ft.Text("Função: GERADOR DE TRACKS", size=28, weight=ft.FontWeight.BOLD),
                ]
            ),
            ft.Text(
                "Escolha o arquivo MIDI e crie novas tracks separadas por channel, nomeadas pelo instrumento mais provável."
            ),
            ft.Divider(),
            ft.Row(
                [
                    ft.Button(
                        content="Escolher arquivo MIDI",
                        icon=ft.Icons.UPLOAD_FILE,
                        on_click=open_channels_midi_file,
                    ),
                    save_channels_button,
                ],
                wrap=True,
            ),
            channels_selected_file_text,
            channels_found_text,
            ft.Button(
                content="Criar tracks por channel",
                icon=ft.Icons.AUTO_FIX_HIGH,
                on_click=process_channels,
            ),
            channels_result_text,
            ft.Divider(),
            ft.Text("Status", size=18, weight=ft.FontWeight.BOLD),
            channels_status_text,
        ],
    )

    drums_view = ft.View(
        route="/drums",
        controls=[
            ft.Row(
                [
                    ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=go_home),
                    ft.Text("Função: SEPARADOR DE BATERIA", size=28, weight=ft.FontWeight.BOLD),
                ]
            ),
            ft.Text(
                "Escolha o arquivo MIDI para preparar a divisão da bateria em novas tracks. "
            ),
            ft.Divider(),
            ft.Row(
                [
                    ft.Button(
                        content="Escolher arquivo MIDI",
                        icon=ft.Icons.UPLOAD_FILE,
                        on_click=open_drums_midi_file,
                    ),
                    save_drums_button,
                ],
                wrap=True,
            ),
            drums_selected_file_text,
            drums_track_dropdown,
            drums_found_text,
            ft.Button(
                content="Executar divisão de bateria",
                icon=ft.Icons.AUTO_FIX_HIGH,
                on_click=process_drums,
            ),
            drums_result_text,
            ft.Divider(),
            ft.Text("Status", size=18, weight=ft.FontWeight.BOLD),
            drums_status_text,
        ],
    )

    voices_view = ft.View(
        route="/vozes",
        controls=[
            ft.Row(
                [
                    ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=go_home),
                    ft.Text("Função: DIVISOR DE VOZES", size=28, weight=ft.FontWeight.BOLD),
                ]
            ),
            ft.Text(
                "Escolha o arquivo MIDI, selecione a track e defina em quantas novas tracks deseja dividir as notas simultâneas, da mais aguda para a mais grave."
            ),
            ft.Divider(),
            ft.Row(
                [
                    ft.Button(
                        content="Escolher arquivo MIDI",
                        icon=ft.Icons.UPLOAD_FILE,
                        on_click=open_voices_midi_file,
                    ),
                    save_voices_button,
                ],
                wrap=True,
            ),
            voices_selected_file_text,
            ft.Row([voices_track_dropdown, voices_count_dropdown], wrap=True),
            ft.Button(
                content="Executar divisão de vozes",
                icon=ft.Icons.AUTO_FIX_HIGH,
                on_click=process_voices,
            ),
            voices_result_text,
            ft.Divider(),
            ft.Text("Status", size=18, weight=ft.FontWeight.BOLD),
            voices_status_text,
        ],
    )

    drums_auto_view = ft.View(
        route="/drums_auto",
        controls=[
            ft.Row(
                [
                    ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=go_home),
                    ft.Text("Função: BATERIA AUTOMÁTICA", size=28, weight=ft.FontWeight.BOLD),
                ]
            ),
            ft.Text(
                "Escolha o arquivo MIDI para criar automaticamente as tracks BassDrum, SnareDrum, Cymbal e Bongo."
            ),
            ft.Divider(),
            ft.Row(
                [
                    ft.Button(
                        content="Escolher arquivo MIDI",
                        icon=ft.Icons.UPLOAD_FILE,
                        on_click=open_drums_auto_midi_file,
                    ),
                    save_drums_auto_button,
                ],
                wrap=True,
            ),
            drums_auto_selected_file_text,
            drums_auto_track_dropdown,
            drums_auto_found_text,
            ft.Button(
                content="Executar divisão automática de bateria",
                icon=ft.Icons.AUTO_FIX_HIGH,
                on_click=process_drums_auto,
            ),
            drums_auto_result_text,
            ft.Divider(),
            ft.Text("Status", size=18, weight=ft.FontWeight.BOLD),
            drums_auto_status_text,
        ],
    )

    bend_view = ft.View(
        route="/pitch_bend",
        controls=[
            ft.Row(
                [
                    ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=go_home),
                    ft.Text("Função: PITCH BEND", size=28, weight=ft.FontWeight.BOLD),
                ]
            ),
            ft.Text(
                "Escolha o arquivo MIDI, selecione a track e converta o pitch bend em notas reais criando uma nova track."
            ),
            ft.Divider(),
            ft.Row(
                [
                    ft.Button(
                        content="Escolher arquivo MIDI",
                        icon=ft.Icons.UPLOAD_FILE,
                        on_click=open_bend_midi_file,
                    ),
                    save_bend_button,
                ],
                wrap=True,
            ),
            bend_selected_file_text,
            ft.Row([bend_track_dropdown, bend_range_field], wrap=True),
            ft.Button(
                content="Executar conversão de pitch bend",
                icon=ft.Icons.AUTO_FIX_HIGH,
                on_click=process_bend,
            ),
            bend_result_text,
            ft.Divider(),
            ft.Text("Status", size=18, weight=ft.FontWeight.BOLD),
            bend_status_text,
        ],
    )

    preview_view = ft.View(
        route="/midibard2_preview",
        controls=[
            ft.Row(
                [
                    ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=go_home),
                    ft.Text("Função: PREVIEW", size=28, weight=ft.FontWeight.BOLD),
                ]
            ),
            ft.Text(
                "Gera um preview da sua música seguindo as regras práticas do Midibard2."
            ),
            ft.Divider(),
            ft.Row(
                [
                    ft.Button(
                        content="Escolher arquivo MIDI",
                        icon=ft.Icons.UPLOAD_FILE,
                        on_click=open_preview_midi_file,
                    ),
                    build_preview_button,
                    play_preview_button,
                    pause_preview_button,
                    stop_preview_button,
                    save_preview_button,
                ],
                wrap=True,
            ),
            preview_selected_file_text,

            ft.Row(
                [
                    preview_volume_text,
                    preview_volume_slider,
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),

            ft.Divider(),
            ft.Text("Selecione as tracks:", size=16, weight=ft.FontWeight.BOLD),
            ft.Row(
                [
                    mark_all_preview_tracks_button,
                    unmark_all_preview_tracks_button,
                ],
                wrap=True,
            ),
            preview_track_checks,
            ft.Divider(),
            ft.Text("Status", size=14, weight=ft.FontWeight.BOLD),
            preview_status_text,
        ],
    )

    def route_change(e=None):
        page.views.clear()

        if page.route == "/acordes":
            page.views.append(home_view)
            page.views.append(chords_view)
        elif page.route == "/channels":
            page.views.append(home_view)
            page.views.append(channels_view)
        elif page.route == "/drums":
            page.views.append(home_view)
            page.views.append(drums_view)
        elif page.route == "/vozes":
            page.views.append(home_view)
            page.views.append(voices_view)
        elif page.route == "/drums_auto":
            page.views.append(home_view)
            page.views.append(drums_auto_view)
        elif page.route == "/pitch_bend":
            page.views.append(home_view)
            page.views.append(bend_view)
        elif page.route == "/midibard2_preview":
            page.views.append(home_view)
            page.views.append(preview_view)
        else:
            page.views.append(home_view)

        page.update()

    async def view_pop(e):
        if e.view is not None and e.view in page.views:
            page.views.remove(e.view)

        top_view = page.views[-1]
        await page.push_route(top_view.route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    route_change()


if __name__ == "__main__":
    ft.run(main, view=ft.AppView.FLET_APP)