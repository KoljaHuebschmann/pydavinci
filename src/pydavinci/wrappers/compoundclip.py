from typing import TYPE_CHECKING, Any, Dict, List, Optional

from pydavinci.utils import (
    TRACK_ERROR,
    TRACK_TYPES,
    as_list,
    get_resolveobjs,
    is_resolve_obj,
)
from pydavinci.wrappers.marker import MarkerCollection

if TYPE_CHECKING:
    from pydavinci.wrappers._resolve_stubs import (
        PyRemoteCompoundClip,
        TimelineItemPosition,
    )
    from pydavinci.wrappers.gallerystill import GalleryStill
    from pydavinci.wrappers.mediapoolitem import MediaPoolItem
    from pydavinci.wrappers.timelineitem import TimelineItem

MARK_TYPES = ["video", "audio", "all"]


class CompoundClip:
    """The contents of a compound clip: its tracks and items."""

    def __init__(self, *args: Any) -> None:
        if not args or not is_resolve_obj(args[0]):
            raise TypeError(
                f"{type(args[0]) if args else 'no argument'} is not a valid "
                f"{self.__class__.__name__} type"
            )
        self._obj: "PyRemoteCompoundClip" = args[0]
        self.markers = MarkerCollection(self)

    @property
    def name(self) -> str:
        """Gets compound clip ``name``"""
        return self._obj.GetName()

    @name.setter
    def name(self, name: str) -> bool:
        """Sets compound clip ``name``"""
        return self._obj.SetName(name)

    @property
    def id(self) -> str:
        """Gets compound clip unique ID"""
        return self._obj.GetUniqueId()

    @property
    def mediapoolitem(self) -> Optional["MediaPoolItem"]:
        """Returns the ``MediaPoolItem`` the compound clip corresponds to"""
        from pydavinci.wrappers.mediapoolitem import MediaPoolItem

        _obj = self._obj.GetMediaPoolItem()
        if not _obj:
            return None
        return MediaPoolItem(_obj)

    @property
    def start_frame(self) -> int:
        """Gets compound clip start frame number, relative to its first item"""
        return self._obj.GetStartFrame()

    @property
    def end_frame(self) -> int:
        """Gets compound clip end frame number, relative to its first item"""
        return self._obj.GetEndFrame()

    @property
    def start_timecode(self) -> str:
        """Gets or sets the compound clip start timecode"""
        return self._obj.GetStartTimecode()

    @start_timecode.setter
    def start_timecode(self, timecode: str) -> bool:
        return self._obj.SetStartTimecode(timecode)

    @property
    def mark_in_out(self) -> Dict[str, Dict[str, int]]:
        """Gets compound clip in/out marks"""
        return self._obj.GetMarkInOut()

    def set_mark_in_out(self, mark_in: int, mark_out: int, mark_type: str = "all") -> bool:
        """Sets the compound clip in/out marks"""
        if mark_type not in MARK_TYPES:
            raise ValueError(f"Mark type must be one of {MARK_TYPES}")
        return self._obj.SetMarkInOut(mark_in, mark_out, mark_type)

    def clear_mark_in_out(self, mark_type: str = "all") -> bool:
        """Clears the compound clip in/out marks"""
        if mark_type not in MARK_TYPES:
            raise ValueError(f"Mark type must be one of {MARK_TYPES}")
        return self._obj.ClearMarkInOut(mark_type)

    @property
    def timecode(self) -> str:
        """Gets the current playhead timecode inside the compound clip"""
        return self._obj.GetCurrentTimecode()

    @timecode.setter
    def timecode(self, timecode: str) -> bool:
        """Moves the playhead to ``timecode`` inside the compound clip"""
        return self._obj.SetCurrentTimecode(timecode)

    @property
    def current_video_item(self) -> "TimelineItem":
        """Returns the current video ``TimelineItem`` of the compound clip"""
        from pydavinci.wrappers.timelineitem import TimelineItem

        _obj = self._obj.GetCurrentVideoItem()
        if not _obj:
            return None  # type: ignore
        return TimelineItem(_obj)

    @property
    def selected_clips(self) -> List["TimelineItem"]:
        """Returns the currently selected ``TimelineItem``s of the compound clip"""
        from pydavinci.wrappers.timelineitem import TimelineItem

        return [TimelineItem(x) for x in as_list(self._obj.GetSelectedClips())]

    def open_in_timeline(self) -> bool:
        """Opens the compound clip as a timeline in a new tab and makes it the current timeline"""
        return self._obj.OpenInTimeline()

    def grab_still(self) -> "GalleryStill":
        """Grabs still from the current video clip"""
        from pydavinci.wrappers.gallerystill import GalleryStill

        return GalleryStill(self._obj.GrabStill())

    def grab_all_stills(self, still_frame_source: int) -> List["GalleryStill"]:
        """Grabs stills from all clips at ``still_frame_source`` (1 = first frame, 2 = middle frame)"""
        from pydavinci.wrappers.gallerystill import GalleryStill

        return [GalleryStill(x) for x in as_list(self._obj.GrabAllStills(still_frame_source))]

    # --- tracks --------------------------------------------------------------------------------

    def track_count(self, track_type: str) -> int:
        """Gets track count on ``track_type``"""
        if track_type not in TRACK_TYPES:
            raise ValueError(TRACK_ERROR)
        return self._obj.GetTrackCount(track_type)

    def items(self, track_type: str, track_index: int) -> List["TimelineItem"]:
        """Gets the ``TimelineItem``s of ``track_type``, ``track_index`` (starting at 1)"""
        from pydavinci.wrappers.timelineitem import TimelineItem

        if track_type not in TRACK_TYPES:
            raise ValueError(TRACK_ERROR)
        return [
            TimelineItem(x) for x in as_list(self._obj.GetItemListInTrack(track_type, track_index))
        ]

    def items_by_unique_ids(self, unique_ids: List[str]) -> List["TimelineItem"]:
        """Gets the ``TimelineItem``s matching each id of ``unique_ids``, in the same order"""
        from pydavinci.wrappers.timelineitem import TimelineItem

        # None where there is no match for an id
        return [TimelineItem(x) for x in as_list(self._obj.GetItemsByUniqueIds(unique_ids)) if x]

    def get_track_name(self, track_type: str, track_index: int) -> str:
        """Gets the name of ``track_type``, ``track_index`` (starting at 1)"""
        if track_type not in TRACK_TYPES:
            raise ValueError(TRACK_ERROR)
        return self._obj.GetTrackName(track_type, track_index)

    def set_track_name(self, track_type: str, track_index: int, new_name: str) -> bool:
        """Sets the name of ``track_type``, ``track_index`` (starting at 1) to ``new_name``"""
        if track_type not in TRACK_TYPES:
            raise ValueError(TRACK_ERROR)
        return self._obj.SetTrackName(track_type, track_index, new_name)

    def is_track_enabled(self, track_type: str, track_index: int) -> bool:
        """Returns whether ``track_type``, ``track_index`` (starting at 1) is enabled"""
        if track_type not in TRACK_TYPES:
            raise ValueError(TRACK_ERROR)
        return self._obj.GetIsTrackEnabled(track_type, track_index)

    def set_track_enabled(self, track_type: str, track_index: int, enabled: bool) -> bool:
        """Enables or disables ``track_type``, ``track_index`` (starting at 1)"""
        if track_type not in TRACK_TYPES:
            raise ValueError(TRACK_ERROR)
        return self._obj.SetTrackEnable(track_type, track_index, enabled)

    def get_track_sub_type(self, track_type: str, track_index: int) -> str:
        """Gets the format of an audio ``track_type``, ``track_index`` (starting at 1), e.g. ``"stereo"``"""
        if track_type not in TRACK_TYPES:
            raise ValueError(TRACK_ERROR)
        return self._obj.GetTrackSubType(track_type, track_index)

    def is_track_locked(self, track_type: str, track_index: int) -> bool:
        """Returns whether ``track_type``, ``track_index`` (starting at 1) is locked"""
        if track_type not in TRACK_TYPES:
            raise ValueError(TRACK_ERROR)
        return self._obj.GetIsTrackLocked(track_type, track_index)

    def set_track_locked(self, track_type: str, track_index: int, locked: bool) -> bool:
        """Locks or unlocks ``track_type``, ``track_index`` (starting at 1)"""
        if track_type not in TRACK_TYPES:
            raise ValueError(TRACK_ERROR)
        return self._obj.SetTrackLock(track_type, track_index, locked)

    def add_track(self, track_type: str, sub_track_type: Optional[str] = None) -> bool:
        """Adds a ``track_type``, optionally with audio ``sub_track_type`` like ``"mono"`` or ``"stereo"``"""
        if track_type not in TRACK_TYPES:
            raise ValueError(TRACK_ERROR)
        return self._obj.AddTrack(track_type, sub_track_type)

    def delete_track(self, track_type: str, track_index: int) -> bool:
        """Deletes ``track_type``, ``track_index`` (starting at 1)"""
        if track_type not in TRACK_TYPES:
            raise ValueError(TRACK_ERROR)
        return self._obj.DeleteTrack(track_type, track_index)

    # --- editing -------------------------------------------------------------------------------

    def delete_clips(self, timeline_items: List["TimelineItem"], ripple: bool = False) -> bool:
        """Deletes ``timeline_items`` from the compound clip"""
        return self._obj.DeleteClips(get_resolveobjs(timeline_items), ripple)

    def delete_gaps(self) -> bool:
        """Deletes all gaps between clips in the compound clip, rippling the content to close them"""
        return self._obj.DeleteGaps()

    def set_clips_linked(self, timeline_items: List["TimelineItem"], linked: bool) -> bool:
        """Links or unlinks ``timeline_items``"""
        return self._obj.SetClipsLinked(get_resolveobjs(timeline_items), linked)

    def move_items(
        self,
        timeline_items: List["TimelineItem"],
        position: "TimelineItemPosition",
        move_linked_items: bool = True,
        subframe_precision: bool = False,
    ) -> bool:
        """Moves the leftmost of ``timeline_items`` to ``position`` and the others relative to it"""
        return self._obj.MoveItems(
            get_resolveobjs(timeline_items), position, move_linked_items, subframe_precision
        )

    def __repr__(self) -> str:
        return f"CompoundClip(name={self.name})"
