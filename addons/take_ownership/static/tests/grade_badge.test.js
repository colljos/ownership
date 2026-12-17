import { expect, test } from "@odoo/hoot";
import { defineModels, fields, models, mountView } from "@web/../tests/web_test_helpers";
import { defineMailModels } from "@mail/../tests/mail_test_helpers";

class Device extends models.Model {
    _name = "take.ownership.device";

    condition_grade = fields.Selection({
        selection: [
            ["a", "A (like new)"],
            ["b", "B (light wear)"],
            ["c", "C (visible wear)"],
            ["parts", "Parts (for repair)"],
        ],
    });

    _records = [
        { id: 1, condition_grade: "a" },
        { id: 2, condition_grade: "b" },
        { id: 3, condition_grade: "c" },
        { id: 4, condition_grade: "parts" },
        { id: 5, condition_grade: false },
    ];
}

defineMailModels();
defineModels([Device]);

test("grade badge shows the label and color class of each grade", async () => {
    await mountView({
        resModel: "take.ownership.device",
        type: "list",
        arch: `<list><field name="condition_grade" widget="to_grade_badge"/></list>`,
    });

    const cell = (row) => `.o_data_row:eq(${row}) .o_field_to_grade_badge`;
    const expected = [
        ["a", "A (like new)"],
        ["b", "B (light wear)"],
        ["c", "C (visible wear)"],
        ["parts", "Parts (for repair)"],
    ];
    for (const [row, [grade, label]] of expected.entries()) {
        expect(`${cell(row)} .badge`).toHaveText(label);
        expect(`${cell(row)} .badge`).toHaveClass(`o_take_ownership_grade_${grade}`);
    }
    expect(".o_data_row").toHaveCount(5);
    expect(`${cell(4)} .badge`).toHaveCount(0);
});
