import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { BadgeField, badgeField } from "@web/views/fields/badge/badge_field";

/** A badge whose color follows the selected grade. */
export class GradeBadgeField extends BadgeField {
    get badgeClass() {
        return `o_take_ownership_grade_${this.props.record.data[this.props.name]}`;
    }
}

export const gradeBadgeField = {
    ...badgeField,
    component: GradeBadgeField,
    displayName: _t("Grade Badge"),
    supportedTypes: ["selection"],
    supportedOptions: [],
    fieldDependencies: [],
    extractProps: () => ({}),
};

registry.category("fields").add("to_grade_badge", gradeBadgeField);
