from dataclasses import dataclass

from aiosqlite import Row


@dataclass(frozen=True, slots=True)
class SmileAllowed:
    text: str
    image: str
    audio: str
    sticker: str

    @classmethod
    def from_allowed_content(cls, allowed_content: "AllowedContent") -> "SmileAllowed":
        yes, no = "✅", "❌"
        return cls(
            yes if allowed_content.text else no,
            yes if allowed_content.image else no,
            yes if allowed_content.audio else no,
            yes if allowed_content.sticker else no,
        )

@dataclass(frozen=True, slots=True)
class AllowedContent:
    text: bool
    image: bool
    audio: bool
    sticker: bool

    @classmethod
    def from_row(cls, row: Row) -> "AllowedContent":
        return cls(
            text=bool(int(row["allowed_answer_content"][0])),
            image=bool(int(row["allowed_answer_content"][1])),
            audio=bool(int(row["allowed_answer_content"][2])),
            sticker=bool(int(row["allowed_answer_content"][3]))
        )

    def as_str(self) -> str:
        return "".join((
            "1" if self.text else "0",
            "1" if self.image else "0",
            "1" if self.audio else "0",
            "1" if self.sticker else "0",
        ))

    def as_smile(self) -> SmileAllowed:
        return SmileAllowed.from_allowed_content(self)

    def toggle(self,
        text: bool | None = None,
        image: bool | None = None,
        audio: bool | None = None,
        sticker: bool | None = None,
        content_type: str | None = None
    ) -> "AllowedContent":

        if content_type is not None:
            if content_type == "text":
                return AllowedContent((not self.text), self.image, self.audio, self.sticker)
            elif content_type == "image":
                return AllowedContent(self.text, (not self.image), self.audio, self.sticker)
            elif content_type == "audio":
                return AllowedContent(self.text, self.image, (not self.audio), self.sticker)
            elif content_type == "sticker":
                return AllowedContent(self.text, self.image, self.audio, (not self.sticker))


        return AllowedContent(
            text=(not self.text) if text is not None else self.text,
            image=(not self.image) if image is not None else self.image,
            audio=(not self.audio) if audio is not None else self.audio,
            sticker=(not self.sticker) if sticker is not None else self.sticker
        )


@dataclass(frozen=True, slots=True)
class AnswerContent:
    text: str | None
    image: str | None
    audio: str | None
    sticker: str | None

    @classmethod
    def from_row(cls, row: Row) -> "AnswerContent":
        return cls(
            text=row["answer_text"],
            image=row["answer_image_id"],
            audio=row["answer_audio_id"],
            sticker=row["answer_sticker_id"]
        )

    def only_allowed(self, allowed: AllowedContent) -> "AnswerContent":
        return AnswerContent(
            text=self.text if allowed.text else None,
            image=self.image if allowed.image else None,
            audio=self.audio if allowed.audio else None,
            sticker=self.sticker if allowed.sticker else None
        )

    def is_having(self) -> "AnswerContent":
        return AnswerContent(
            text=self.text if self.text is not None and len(str(self.text)) < 25 else (str(self.text)[:25] + "..." if self.text is not None else "NO"),
            image="YES" if self.image is not None else "NO",
            audio="YES" if self.audio is not None else "NO",
            sticker="YES" if self.sticker is not None else "NO"
        )




@dataclass(frozen=True, slots=True)
class User:
    user_id:                int
    connection_id:          str | None
    answer_content:         AnswerContent
    allowed_answer_content: AllowedContent


    @classmethod
    def from_row(cls, row: Row):
        return cls(
            user_id=row["user_id"],
            connection_id=row["connection_id"],
            answer_content=AnswerContent.from_row(row),
            allowed_answer_content=AllowedContent.from_row(row)
        )
