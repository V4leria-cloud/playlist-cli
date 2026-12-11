"""playlistcli — пакет для фильтрации и анализа музыкальных плейлистов."""

from .analyzers import Playlist
from .pipeline import MusicPipeline

__version__ = "1.0.0"
__all__ = ["Playlist", "MusicPipeline", "__version__"]