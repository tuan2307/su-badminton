import json
from dataclasses import dataclass
from typing import Dict, List, Tuple
from pathlib import Path

import streamlit as st


# -------------------------- Cấu hình giải đấu --------------------------
GROUP_A_TEAMS = [
    "Lập + Phát",
    "Chiến + Tường",
    "Nguyên + Phu",
    "Vinh + Thơm",
]

GROUP_B_TEAMS = [
    "Duy + Phương",
    "Đức + Hợp",
    "Lộc + Tuấn",
    "Đăng + Ngọc",
]


@dataclass
class Match:
    team1: str
    team2: str


def generate_round_robin_pairs(teams: List[str]) -> List[Match]:
    pairs: List[Match] = []
    for i in range(len(teams)):
        for j in range(i + 1, len(teams)):
            pairs.append(Match(teams[i], teams[j]))
    return pairs


def calc_points(teams: List[str], winners: Dict[str, str]) -> Dict[str, int]:
    points = {t: 0 for t in teams}
    for key, winner in winners.items():
        if winner:
            points[winner] += 1
    return points


def standings_from_points(points: Dict[str, int]) -> List[Tuple[str, int]]:
    # Sắp xếp theo điểm giảm dần, rồi theo tên để ổn định khi hòa điểm
    return sorted(points.items(), key=lambda x: (-x[1], x[0]))


def group_ui(group_name: str, teams: List[str], state_key_prefix: str) -> Tuple[List[Match], Dict[str, str]]:
    st.subheader(f"Bảng {group_name}")
    pairs = generate_round_robin_pairs(teams)

    winners: Dict[str, str] = {}
    for idx, m in enumerate(pairs):
        match_key = f"{state_key_prefix}_match_{idx}"
        label = f"Trận: {m.team1} vs {m.team2}"
        default = st.session_state.get(match_key, "")
        choice = st.radio(
            label,
            options=["", m.team1, m.team2],
            format_func=lambda x: "Chưa chọn" if x == "" else x,
            key=match_key,
            horizontal=True,
        )
        winners[f"{m.team1}|{m.team2}"] = choice
    return pairs, winners


def save_state(filename: str = "tournament_state.json") -> None:
    snapshot = {k: v for k, v in st.session_state.items()}
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, ensure_ascii=False, indent=2)
    st.success(f"Đã lưu trạng thái vào {filename}")


def load_state(filename: str = "tournament_state.json") -> None:
    try:
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)
        st.session_state.update(data)
        st.success("Đã tải trạng thái từ file")
    except FileNotFoundError:
        st.warning("Chưa có file lưu trạng thái")


def main() -> None:
    st.set_page_config(page_title="Giải Cầu Lông - Tính điểm", layout="wide")
    st.title("Giải cầu lông - CLB: SU-BADMINTON")

    # Đường dẫn tuyệt đối tới thư mục dự án (thư mục chứa main.py)
    base_dir = Path(__file__).parent
    assets_dir = base_dir / "assets"

    def find_image_path(folder: Path, base_name: str) -> Path:
        """Tìm ảnh theo tên base (logo/team) với nhiều khả năng đuôi, kể cả đuôi kép.

        Trả về Path tồn tại đầu tiên theo thứ tự ưu tiên.
        """
        candidates: List[Path] = []
        # Đuôi chuẩn
        for ext in [".png", ".jpg", ".jpeg"]:
            candidates.append(folder / f"{base_name}{ext}")
        # Đuôi kép (lỗi thường gặp khi lưu file trên Windows)
        for ext in [".png.png", ".jpg.jpg", ".jpeg.jpeg"]:
            candidates.append(folder / f"{base_name}{ext}")
        # Các file bất kỳ khớp base_name.* (đặt sau để không lấn át ưu tiên trên)
        for p in sorted(folder.glob(f"{base_name}.*")):
            candidates.append(p)
        for p in candidates:
            if p.exists():
                return p
        return folder / f"{base_name}.png"  # không tồn tại, trả về mặc định để hiển thị cảnh báo

    with st.sidebar:
        # Trang trí logo mặc định từ thư mục assets
        st.header("SU-BADMINTON")
        logo_to_use = find_image_path(assets_dir, "logo")
        if logo_to_use.exists():
            st.image(str(logo_to_use), use_column_width=True)
        else:
            st.warning(f"Thiếu ảnh logo: thêm file {assets_dir / 'logo.png'} hoặc {assets_dir / 'logo.jpg'}")
        # with st.expander("Chi tiết đường dẫn ảnh", expanded=False):
            st.text(f"Logo sử dụng: {logo_to_use} - exists={logo_to_use.exists()}")
        # with st.expander("Debug thư mục assets", expanded=False):
            st.text(f"Base dir (main.py): {base_dir}")
            st.text(f"Assets dir: {assets_dir}")
            try:
                items = sorted([p.name for p in assets_dir.iterdir()]) if assets_dir.exists() else []
            except Exception:
                items = []
            st.text("Files in assets: " + (", ".join(items) if items else "<none>"))

        st.header("Trạng thái")
        if st.button("Lưu trạng thái"):
            save_state()
        if st.button("Tải trạng thái"):
            load_state()
        if st.button("Xóa lựa chọn (reset)"):
            st.session_state.clear()
            st.experimental_rerun()

    # Banner ảnh đội nhóm mặc định
    banner_to_use = find_image_path(assets_dir, "team")
    if banner_to_use.exists():
        st.image(str(banner_to_use), use_column_width=True)
    # with st.expander("Chi tiết đường dẫn banner", expanded=False):
    #     st.text(f"Banner sử dụng: {banner_to_use} - exists={banner_to_use.exists()}")

    # -------------------------- Vòng bảng --------------------------
    colA, colB = st.columns(2)
    with colA:
        pairs_a, winners_a = group_ui("A", GROUP_A_TEAMS, "A")
        points_a = calc_points(GROUP_A_TEAMS, winners_a)
        st.markdown("**Bảng điểm A**")
        for team, p in standings_from_points(points_a):
            st.write(f"{team}: {p} điểm")

    with colB:
        pairs_b, winners_b = group_ui("B", GROUP_B_TEAMS, "B")
        points_b = calc_points(GROUP_B_TEAMS, winners_b)
        st.markdown("**Bảng điểm B**")
        for team, p in standings_from_points(points_b):
            st.write(f"{team}: {p} điểm")

    st.divider()

    # -------------------------- Chọn top 2 mỗi bảng --------------------------
    st.header("Top 2 mỗi bảng")
    auto_pick = st.toggle("Tự động chọn Top 2 theo điểm", value=True)
    a_sorted = [t for t, _ in standings_from_points(points_a)]
    b_sorted = [t for t, _ in standings_from_points(points_b)]

    if auto_pick:
        # Chọn tự động theo điểm
        a1, a2 = (a_sorted[0] if len(a_sorted) > 0 else ""), (a_sorted[1] if len(a_sorted) > 1 else "")
        b1, b2 = (b_sorted[0] if len(b_sorted) > 0 else ""), (b_sorted[1] if len(b_sorted) > 1 else "")
        st.success(f"Bảng A: A1 = {a1}, A2 = {a2}")
        st.success(f"Bảng B: B1 = {b1}, B2 = {b2}")
    else:
        # Cho phép chọn thủ công như trước
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Bảng A - Top 2")
            a1 = st.selectbox("Hạng 1 A", options=[""] + a_sorted, key="A_rank1")
            remaining_a = [t for t in a_sorted if t != a1]
            a2 = st.selectbox("Hạng 2 A", options=[""] + remaining_a, key="A_rank2")
        with col2:
            st.subheader("Bảng B - Top 2")
            b1 = st.selectbox("Hạng 1 B", options=[""] + b_sorted, key="B_rank1")
            remaining_b = [t for t in b_sorted if t != b1]
            b2 = st.selectbox("Hạng 2 B", options=[""] + remaining_b, key="B_rank2")

    if all([a1, a2, b1, b2]):
        st.success("Đã sẵn sàng vào vòng bán kết")
    else:
        st.info("Cần đủ Top 2 cho cả hai bảng để mở khóa vòng loại trực tiếp")

    st.divider()

    # -------------------------- Loại trực tiếp --------------------------
    st.header("Vòng loại trực tiếp")
    if all([a1, a2, b1, b2]):
        st.subheader("Bán kết")
        semi1_key = "semi1_winner"
        semi2_key = "semi2_winner"

        s1 = st.radio(
            f"Bán kết 1: {a1} (A1) vs {b2} (B2)",
            options=["", a1, b2],
            format_func=lambda x: "Chưa chọn" if x == "" else x,
            key=semi1_key,
            horizontal=True,
        )

        s2 = st.radio(
            f"Bán kết 2: {b1} (B1) vs {a2} (A2)",
            options=["", b1, a2],
            format_func=lambda x: "Chưa chọn" if x == "" else x,
            key=semi2_key,
            horizontal=True,
        )

        if s1 and s2:
            finalists = [s1, s2]
            third_place_players = [t for t in [a1, b2, b1, a2] if t not in finalists]

            st.subheader("Chung kết")
            final_win = st.radio(
                f"{finalists[0]} vs {finalists[1]}",
                options=["", finalists[0], finalists[1]],
                format_func=lambda x: "Chưa chọn" if x == "" else x,
                key="final_winner",
                horizontal=True,
            )

            st.subheader("Tranh hạng ba")
            third_win = st.radio(
                f"{third_place_players[0]} vs {third_place_players[1]}",
                options=["", third_place_players[0], third_place_players[1]],
                format_func=lambda x: "Chưa chọn" if x == "" else x,
                key="third_winner",
                horizontal=True,
            )

            if final_win and third_win:
                champion = final_win
                runner_up = finalists[0] if finalists[1] == final_win else finalists[1]
                third = third_win
                fourth = (
                    third_place_players[0]
                    if third_place_players[1] == third_win
                    else third_place_players[1]
                )

                st.success("Kết quả chung cuộc")
                st.markdown(
                    f"""
                    - 🥇 Vô địch: **{champion}**
                    - 🥈 Á quân: **{runner_up}**
                    - 🥉 Hạng ba: **{third}**
                    - Hạng tư: {fourth}
                    """
                )
        else:
            st.info("Hãy chọn đội thắng cho cả hai trận bán kết")


if __name__ == "__main__":
    main()


