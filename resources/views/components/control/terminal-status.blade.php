@props(['terminal'])

<flux:callout
    :variant="$terminal['ready'] ? 'success' : 'warning'"
    :icon="$terminal['online'] ? 'signal' : 'signal-slash'"
    :heading="$terminal['heading']"
    :text="$terminal['text']"
/>
