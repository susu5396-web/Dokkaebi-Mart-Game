"""화면 음악과 게임 이벤트 효과음을 한곳에서 관리한다."""
from pathlib import Path

import pico2d


AUDIO_DIR = Path(__file__).resolve().parent / 'assets' / 'audio'
MUSIC_FILES = {
    'menu': '시작과 로비음악.mp3',
    'game': '게임 플레이 노래.mp3',
}
EFFECT_FILES = {
    'click': '매대 물건선택.mp3',
    'win': '게임성공.mp3',
    'timeout': '타임 오버 실패 소리.mp3',
    'preparation_success': '바람떡 미니게임 성공.mp3',
    'preparation_failure': '바람떡 미니게임 실패.mp3',
    'theft': '물건 훔치기 및 되찾기.mp3',
}


class GameAudio:
    def __init__(self):
        self.music = {key: pico2d.load_music(str(AUDIO_DIR / filename))
                      for key, filename in MUSIC_FILES.items()}
        self.effects = {key: pico2d.load_wav(str(AUDIO_DIR / filename))
                        for key, filename in EFFECT_FILES.items()}
        # SDL_mixer 음량 범위는 0~128. 짧은 버튼음이 BGM에 묻히지 않게 둔다.
        self.music_volume = 42
        for key, effect in self.effects.items():
            effect.set_volume(108 if key == 'click' else 100)
        self.current_music = None

    def set_scene(self, scene):
        track = 'game' if scene in ('preparation', 'stage') else 'menu'
        if track == self.current_music:
            return
        music = self.music[track]
        music.set_volume(self.music_volume)
        music.repeat_play()
        self.current_music = track

    def play(self, name):
        self.effects[name].play()

    def stop(self):
        if self.current_music is not None:
            self.music[self.current_music].stop()
            self.current_music = None
