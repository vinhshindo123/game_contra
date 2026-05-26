/**
 * CONTRA: HỒNG THỦY KÝ SINH - Story Data
 * Dữ liệu cốt truyện cho từng màn chơi
 */

const GAME_STORIES = {
    1: {
        id: 1,
        title: "MÀN 1: THÀNH PHỐ CHẠNG VẠNG",
        shortName: "THÀNH PHỐ CHẠNG VẠNG",
        boss: "Trực Thăng Nhiễm Nấm",
        objective: "Tiêu diệt 10 kẻ địch → Đối đầu với boss",
        difficulty: "Dễ",
        infectionRisk: "THẤP",
        story: [
            "Màn đêm vĩnh cửu bao trùm thành phố.",
            "Xác người bị mạng nấm dính chặt vào tường...",
            "Lính Red Talon đã bị nấm ăn mòn một phần, nhưng chúng vẫn chiến đấu.",
            "",
            "Những bóng đen bất ngờ lao ra từ đống đổ nát.",
            "\"Xác sống\" - những nạn nhân của Miasma - tấn công bất kỳ ai còn sống.",
            "",
            "Bầu trời vang lên tiếng cánh quạt trực thăng...",
            "Một thứ gì đó khổng lồ đang tiến đến từ phía chân trời.",
            "Đó không phải trực thăng bình thường - nó bị nhiễm nấm hoàn toàn."
        ],
        introLines: [
            "MÀN 1: THÀNH PHỐ CHẠNG VẠNG",
            "",
            "Màn đêm vĩnh cửu bao trùm thành phố.",
            "Xác người bị mạng nấm dính chặt vào tường...",
            "Lính Red Talon đã bị nấm ăn mòn một phần.",
            '"Xác sống" bất ngờ lao ra tấn công.',
            "",
            "MỤC TIÊU: Tiêu diệt 10 kẻ địch",
            "BOSS: Trực Thăng Nhiễm Nấm",
        ]
    },
    2: {
        id: 2,
        title: "MÀN 2: CĂN CỨ NGẦM",
        shortName: "CĂN CỨ NGẦM",
        boss: "Xe Tăng Nhện",
        objective: "Tiêu diệt 10 kẻ địch → Tiêu diệt Xe Tăng Nhện",
        difficulty: "Trung bình",
        infectionRisk: "TRUNG BÌNH",
        story: [
            "Căn cứ ngầm của Red Talon - nơi diễn ra những thí nghiệm kinh hoàng nhất.",
            "Hành lang trơn trượt bởi máu đen và chất nhầy không rõ nguồn gốc.",
            "",
            "Các bồn thủy tinh vỡ tan, bên trong chứa nội tạng người...",
            "và những thứ không còn là người nữa.",
            "",
            "\"Người thì thầm\" - sinh vật không mặt với làn da tái nhợt...",
            "Chúng không tấn công trực tiếp, mà thì thầm vào tai bạn.",
            "Một lời thì thầm cũng đủ để Miasma xâm nhập tâm trí.",
            "",
            "Sâu trong hầm tối, tiếng động cơ gầm rú vọng ra.",
            "Xe Tăng Nhện - vũ khí lai giữa cơ khí và sinh học - đang chờ đợi."
        ],
        introLines: [
            "MÀN 2: CĂN CỨ NGẦM",
            "",
            "Hành lang trơn trượt bởi máu đen...",
            "Các bồn thủy tinh chứa nội tạng người.",
            '"Người thì thầm" - sinh vật không mặt...',
            "",
            "MỤC TIÊU: Tiêu diệt 10 kẻ địch",
            "BOSS: Xe Tăng Nhện",
        ]
    },
    3: {
        id: 3,
        title: "MÀN 3: THÁC ĐỘC TỐ",
        shortName: "THÁC ĐỘC TỐ",
        boss: "Khối Thịt Ký Sinh",
        objective: "Tiêu diệt 10 kẻ địch → Hạ gục Khối Thịt Ký Sinh",
        difficulty: "Khó",
        infectionRisk: "CAO",
        story: [
            "Đầm lầy nấm mốc với sương Miasma dày đặc đến mức không thể nhìn rõ.",
            "Từng bước chân tạo ra tiếng lép nhép trên thảm nấm thối rữa.",
            "",
            "Cây cối ở đây đã mọc đầy MẮT - chúng NHÌN bạn từ mọi phía.",
            "Đôi khi bạn nghe thấy tiếng khóc trẻ con từ gốc cây xa.",
            "",
            "Trung tâm đầm lầy, một khối thịt khổng lồ đang co bóp nhịp nhàng.",
            "Đó là Khối Thịt Ký Sinh - nơi Miasma sinh sôi mạnh nhất."
        ],
        introLines: [
            "MÀN 3: THÁC ĐỘC TỐ",
            "",
            "Đầm lầy nấm mốc với sương Miasma dày đặc.",
            "Cây cối mọc đầy MẮT nhìn theo bạn.",
            "Tìm bọt khí sạch để thở!",
            "",
            "MỤC TIÊU: Tiêu diệt 10 kẻ địch",
            "BOSS: Khối Thịt Ký Sinh",
        ]
    },
    4: {
        id: 4,
        title: "MÀN 4: XƯỞNG MÁU",
        shortName: "XƯỞNG MÁU",
        boss: "Tay Đập Đôi",
        objective: "Tiêu diệt 12 kẻ địch → Đập tan Tay Đập Đôi",
        difficulty: "Rất khó",
        infectionRisk: "RẤT CAO",
        story: [
            "Nhà máy chế biến thịt... nhưng nguyên liệu không phải gia súc.",
            "Băng chuyền chở xác người, vẫn còn nguyên quân phục.",
            "",
            "Máy cắt, máy băm, máy ép - tất cả đều vận hành tự động.",
            "",
            "Bức tường rung lên từng hồi. \"TAY ĐẬP ĐÔI\" - hai cánh tay cơ khí khổng lồ.",
            "ĐỪNG ĐỨNG YÊN QUÁ LÂU."
        ],
        introLines: [
            "MÀN 4: XƯỞNG MÁU",
            "",
            "Nhà máy lắp ráp... cơ thể người.",
            "Băng chuyền chở xác chết.",
            "Máy ép khổng lồ sẵn sàng nghiền nát.",
            "",
            "MỤC TIÊU: Tiêu diệt 10 kẻ địch",
            "BOSS: Tay Đập Đôi",
        ]
    },
    5: {
        id: 5,
        title: "MÀN 5: TÂM ĐỊA NGỤC",
        shortName: "TÂM ĐỊA NGỤC",
        boss: "Tim Tổ Ong",
        objective: "Tiêu diệt 15 kẻ địch → Phá hủy trái tim của Red Talon",
        difficulty: "Ác mộng",
        infectionRisk: "TỬ VONG",
        story: [
            "Tử cung khổng lồ - trái tim và bộ não của Red Talon.",
            "Bạn đã đi quá sâu. Không còn đường lui.",
            "",
            "Tường thịt co bóp như cơ hoành, mỗi lần thở ra lại phun sương Miasma.",
            "Khuôn mặt người lốm đốm trên vách - họ kêu cứu, nhưng đã hóa thạch từ lâu.",
            "",
            "TIM TỔ ONG - trái tim của cơn ác mộng. Đập cùng nhịp với nỗi sợ của bạn.",
            "Phá hủy nó... hoặc biến thành một phần của nó mãi mãi.",
            "",
            "\"KẾT THÚC CƠN ÁC MỘNG, CHIẾN BINH.\""
        ],
        introLines: [
            "MÀN 5: TÂM ĐỊA NGỤC RED TALON",
            "",
            "Tử cung khổng lồ - trái tim của Red Talon.",
            "Tường thịt co bóp, mặt người kêu cứu.",
            "NÓ ĐANG NHÌN BẠN.",
            "",
            "MỤC TIÊU: Tiêu diệt 10 kẻ địch",
            "BOSS: Tim Tổ Ong",
            "KẾT THÚC CƠN ÁC MỘNG!",
        ]
    }
};

// Hàm lấy story theo màn
function getStageStory(stageId) {
    return GAME_STORIES[stageId] || GAME_STORIES[1];
}

// Hàm lấy intro lines (dùng cho thanh intro trong game)
function getStageIntroLines(stageId) {
    const story = getStageStory(stageId);
    return story.introLines || [`MÀN ${stageId}`, "", "Hãy chiến đấu!"];
}

// Export
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { GAME_STORIES, getStageStory, getStageIntroLines };
}